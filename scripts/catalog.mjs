export default {
  input: process.env.UTOK_CATALOG,
  platform: 'node',
  treeshake: { moduleSideEffects: false },
  external: id => id === '@oh-my-pi/pi-utils' || id === 'bun' || id.startsWith('@oh-my-pi/pi-natives'),
  output: { file: 'dist/resolve.cjs', format: 'cjs', minify: true },
  plugins: [{
    name: 'standalone',
    generateBundle(_, files) {
      for (const file of Object.values(files)) {
        if (file.type === 'chunk' && (file.imports.length || file.dynamicImports.length)) {
          this.error(`Unexpected runtime dependency in ${file.fileName}: ${file.imports} ${file.dynamicImports}`);
        }
      }
    },
  }],
};
