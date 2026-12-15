import { cp, mkdir, readdir, readFile, rm, writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';

const outputDirectory = new URL('./dist/', import.meta.url);
try {
  await rm(outputDirectory, { recursive: true, force: true });
} catch (error) {
  if (error?.code === 'EBUSY' || error?.code === 'EPERM') {
    throw new Error(
      'Cannot replace dist/ because another process is using it. Stop the local preview server, then run the build again.',
      { cause: error },
    );
  }

  throw error;
}
await mkdir(outputDirectory);

for (const file of ['index.html', 'styles.css', 'script.js', 'favicon.ico', '_headers', '_redirects']) {
  await cp(new URL(`./website/${file}`, import.meta.url), new URL(`./${file}`, outputDirectory));
}

await cp(new URL('./website/assets/', import.meta.url), new URL('./assets/', outputDirectory), {
  recursive: true,
});

await cp(
  new URL('./website/public/courses/index.html', import.meta.url),
  new URL('./courses/index.html', outputDirectory),
);

for (const course of [
  'ascend310b',
  'deep-learning-fundamentals',
  'python-basic',
  'python-data-analysis',
  'fpga-system-design',
  'embedded-system-design',
  'vlsi-testing-technology',
  'microelectronic-device-modeling',
  'reinforcement-learning',
  'python-scientific-computing',
]) {
  await cp(
    new URL(`./website/public/courses/${course}/`, import.meta.url),
    new URL(`./courses/${course}/`, outputDirectory),
    { recursive: true },
  );

  // These frozen VuePress snapshots predate the move of examples to the repository root.
  if (course === 'python-data-analysis' || course === 'fpga-system-design') {
    const root = fileURLToPath(new URL(`./courses/${course}/`, outputDirectory));
    for (const name of await readdir(root, { recursive: true })) {
      if (!/\.(html|js)$/.test(name)) continue;
      const path = join(root, name);
      const html = await readFile(path, 'utf8');
      const updated = html.replaceAll(`course-materials/${course}`, course);
      if (html !== updated) await writeFile(path, updated);
    }
  }
}

console.log('Built static site and embedded courses to dist/.');
