const { watch } = require('node:fs');
const { spawnSync } = require('node:child_process');

function build() {
  const result = spawnSync(process.execPath, [process.env.npm_execpath, 'run', 'build:js'], {
    stdio: 'inherit'
  });
  if (result.status !== 0) console.error('Build failed. Waiting for changes.');
}

let timer;
watch('assets/js', { recursive: true }, (_, file) => {
  if (!file || !file.endsWith('.js') || file === 'main.min.js') return;
  clearTimeout(timer);
  timer = setTimeout(build, 150);
});
build();
