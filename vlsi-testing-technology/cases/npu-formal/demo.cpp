#include <systemc>
#include <z3++.h>
#include <algorithm>
#include <array>
#include <fstream>
#include <iostream>
#include <stdexcept>

using Image = std::array<int, 64>;
using Scores = std::array<int, 10>;
struct Row { int bias; Image weight; };
using Model = std::array<Row, 10>;

int predict(const Scores& s) {
    return std::max_element(s.begin(), s.end()) - s.begin();
}

// Full precision product, followed by signed accumulator assignment.
template<class T>
T mac(T acc, T pixel, int weight) { return acc + pixel * weight; }

struct Array : sc_core::sc_module {
    const Model& rows;
    Image pixels{};
    Scores wide{}, narrow{};
    int index = 0;
    SC_HAS_PROCESS(Array);
    Array(sc_core::sc_module_name name, const Model& model) : sc_module(name), rows(model) {
        SC_THREAD(run);
    }
    void run() {
        while (true) {
            for (int c = 0; c < 10; ++c) {
                const auto& r = rows[c];
                int x = pixels[index];
                sc_dt::sc_int<16> a = mac(index ? wide[c] : r.bias, x, r.weight[index]);
                sc_dt::sc_int<14> b = mac(index ? narrow[c] : r.bias, x, r.weight[index]);
                wide[c] = a.to_int();
                narrow[c] = b.to_int();
            }
            index = (index + 1) % 64;
            wait(1, sc_core::SC_NS);
        }
    }
    void infer(const Image& x) {
        pixels = x;
        sc_core::sc_start(64, sc_core::SC_NS);
    }
};

Image prove(const Model& model) {
    z3::context ctx;
    z3::solver s(ctx);
    z3::expr_vector x(ctx);
    for (int i = 0; i < 64; ++i) {
        x.push_back(ctx.int_const(("x" + std::to_string(i)).c_str()));
        s.add(x[i] >= 0 && x[i] <= 16);
    }
    z3::expr_vector overflow(ctx), bug(ctx);
    for (const auto& row : model) {
        auto sum = ctx.int_val(row.bias);
        for (int i = 0; i < 64; ++i) {
            sum = mac(sum, x[i], row.weight[i]);
            overflow.push_back(sum < -32768 || sum > 32767);
        }
        bug.push_back(sum < -8192 || sum > 8191);
    }
    // If every exact prefix fits, induction gives equality after every assignment.
    s.push();
    s.add(z3::mk_or(overflow));
    if (s.check() != z3::unsat) throw std::runtime_error("16-bit proof failed");
    std::cout << "UNSAT: 16-bit overflow at any of 640 partial sums\n";
    s.pop();
    // Modular addition preserves the final residue even after intermediate wraps.
    s.add(z3::mk_or(bug));
    if (s.check() != z3::sat) throw std::runtime_error("missing 14-bit witness");
    auto m = s.get_model();
    Image witness{};
    std::cout << "SAT: 14-bit overflow. Synthetic input:\n";
    for (int i = 0; i < 64; ++i) {
        witness[i] = m.eval(x[i]).get_numeral_int();
        std::cout << witness[i] << (i % 8 == 7 ? '\n' : ' ');
    }
    return witness;
}

int sc_main(int, char**) {
    std::ifstream in(".build/digits.txt");
    in.exceptions(std::ios::failbit | std::ios::badbit);
    Model model{};
    for (auto& row : model) {
        in >> row.bias;
        if (row.bias < -8192 || row.bias > 8191) return 1;
        for (int& w : row.weight) {
            in >> w;
            if (w < -128 || w > 127) return 1;
        }
    }
    Array dut("array", model);
    int n, correct = 0, differences = 0;
    in >> n;
    if (n != 360) return 1;
    for (int i = 0; i < n; ++i) {
        Image image{};
        Scores ref{};
        int label;
        in >> label;
        for (int& x : image) {
            in >> x;
            if (x < 0 || x > 16) return 1;
        }
        for (int& score : ref) in >> score;
        dut.infer(image);
        if (dut.wide != ref) throw std::runtime_error("NumPy mismatch");
        differences += dut.narrow != ref;
        correct += predict(dut.wide) == label;
    }
    std::cout << "SystemC: " << correct << "/" << n << " correct, 16-bit matches NumPy, "
              << differences << " images with 14-bit score differences\n";
    auto witness = prove(model);
    dut.infer(witness);
    for (int c = 0; c < 10; ++c) {
        int ref = model[c].bias;
        for (int i = 0; i < 64; ++i) ref += witness[i] * model[c].weight[i];
        if (ref != dut.wide[c]) return 1;
        if (ref != dut.narrow[c])
            std::cout << "Class " << c << ": exact=" << ref << ", 14-bit=" << dut.narrow[c] << "\n";
    }
    std::cout << "Predicted class: 16-bit=" << predict(dut.wide)
              << ", 14-bit=" << predict(dut.narrow) << "\n";
    return dut.wide == dut.narrow ? 1 : 0;
}
