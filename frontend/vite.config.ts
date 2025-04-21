import { defineConfig, loadEnv } from 'vite';
import createAngularPlugin from '@analogjs/vite-plugin-angular';

export default defineConfig(({ mode }) => {
    const env = loadEnv(mode, process.cwd(), '');
  
    return {
      plugins: [
        createAngularPlugin({
          tsconfig: './tsconfig.app.json'
        })
      ],
      server: {
        proxy: {
          '^/filter/models': {
            target: 'http://mlassetselection.essi.upc.edu:8000',
            changeOrigin: true,
            secure: false,
            rewrite: path => path
          }
        }
      }
    };
  });