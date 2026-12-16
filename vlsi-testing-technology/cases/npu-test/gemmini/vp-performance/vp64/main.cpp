#include "core/common/clint.h"
#include "core/rv64/elf_loader.h"
#include "core/rv64/iss.h"
#include "core/rv64/mem.h"
#include "platform/common/bus.h"
#include "platform/common/memory.h"
#include "gemmini_tlm.h"
using namespace rv64;

struct Port: sc_core::sc_module {
    tlm_utils::simple_target_socket<Port> in{"in"};
    tlm_utils::simple_initiator_socket<Port> out{"out"};
    bool ram;
    Port(sc_core::sc_module_name n,bool r):sc_module(n),ram(r){in.register_b_transport(this,&Port::tx);}
    void tx(tlm::tlm_generic_payload& p,sc_core::sc_time& d){
        auto width=p.get_streaming_width();
        if(!ram && !width) p.set_streaming_width(p.get_data_length());
        if(ram && (p.get_address()>=0x10000000 || p.get_data_length()>0x10000000-p.get_address())){
            p.set_response_status(tlm::TLM_ADDRESS_ERROR_RESPONSE);return;
        }
        out->b_transport(p,d);
        // VP++ SimpleMemory leaves status unchanged after a valid copy.
        if(ram && p.get_response_status()==tlm::TLM_INCOMPLETE_RESPONSE) p.set_response_status(tlm::TLM_OK_RESPONSE);
        p.set_streaming_width(width);
    }
};
struct Console:sc_core::sc_module {
    ISS& cpu;
    bool finished=false;
    tlm_utils::simple_target_socket<Console> uart{"uart"},exitport{"exitport"};
    Console(sc_core::sc_module_name n,ISS& c):sc_module(n),cpu(c){
        uart.register_b_transport(this,&Console::put);
        exitport.register_b_transport(this,&Console::stop);
    }
    void put(tlm::tlm_generic_payload& p,sc_core::sc_time&){
        if(p.is_write()) std::putchar(*p.get_data_ptr());
        p.set_response_status(tlm::TLM_OK_RESPONSE);
    }
    void stop(tlm::tlm_generic_payload& p,sc_core::sc_time&){
        if(p.is_write()){finished=true;cpu.sys_exit();}
        p.set_response_status(tlm::TLM_OK_RESPONSE);
    }
};
int sc_main(int argc,char**argv){
    if(argc!=2)return 2;
    VPPP_PROPERTY_SET("", "clock_cycle_period", sc_core::sc_time, sc_core::sc_time(10,sc_core::SC_NS));
    tlm::tlm_global_quantum::instance().set(sc_core::sc_time(1000,sc_core::SC_NS));
    RV_ISA_Config isa;
    isa.clear_misa_extension(csr_misa::B|csr_misa::V|csr_misa::N);
    std::cout<<"RV64GC extensions="<<std::hex<<isa.get_misa_extensions()<<std::dec<<"\n";
    ISS cpu(&isa,0);
    SimpleMemory ram("ram",0x10000000);
    CombinedMemoryInterface iface("iface",cpu);
    iface.bus_lock=std::make_shared<BusLock>();
    CLINT<1> clint("clint");
    clint.target_harts[0]=&cpu;
    GemminiTlm gem("gemmini");
    Console io("console",cpu);
    Port memory("memory",true),mmio("mmio",false);
    SimpleBus<2,5> bus("bus",nullptr,false);
    PortMapping a(0x80000000,0x8fffffff,ram), b(0x10000000,0x10000fff,gem),
        c(0x09000000,0x09000fff,io), e(0x11000000,0x11000fff,io), f(0x02000000,0x0200ffff,clint);
    bus.ports={&a,&b,&c,&e,&f}; bus.mapping_complete();
    iface.isock.bind(bus.tsocks[0]); gem.initiator_socket.bind(bus.tsocks[1]);
    bus.isocks[0].bind(memory.in);memory.out.bind(ram.tsock);
    bus.isocks[1].bind(mmio.in);mmio.out.bind(gem.target_socket);
    bus.isocks[2].bind(io.uart);bus.isocks[3].bind(io.exitport);bus.isocks[4].bind(clint.tsock);
    ELFLoader loader(argv[1]);
    loader.load_executable_image(ram,ram.get_size(),0x80000000);
    auto dmi=MemoryDMI::create_start_size_mapping(ram.data,0x80000000,ram.get_size());
    InstrMemoryProxy fetch(dmi,cpu);
    iface.dmi_add(dmi);iface.dmi_enable(true);
    cpu.init(&fetch,false,&iface,false,&clint,loader.get_entrypoint(),0x8fffffff);
    cpu.error_on_zero_traphandler=true;
    DirectCoreRunner runner(cpu);
    sc_core::sc_start();
    std::cout<<"VP elapsed "<<sc_core::sc_time_stamp()<<"\n";
    return io.finished?0:3;
}
