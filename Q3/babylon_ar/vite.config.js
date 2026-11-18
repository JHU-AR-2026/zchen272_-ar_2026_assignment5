import { defineConfig } from 'vite';
import fs from 'node:fs';
export default defineConfig(({ mode }) => {
  let https;
  if (mode === 'https') {
    const key = process.env.HTTPS_KEY || '.certs/dev-key.pem';
    const cert = process.env.HTTPS_CERT || '.certs/dev-cert.pem';
    if (!fs.existsSync(key) || !fs.existsSync(cert)) throw new Error('Trusted HTTPS certificate missing. See README HTTPS setup; no insecure fallback was started.');
    https = { key: fs.readFileSync(key), cert: fs.readFileSync(cert) };
  }
  const allowedHosts = process.env.Q3_ALLOWED_HOST ? [process.env.Q3_ALLOWED_HOST] : [];
  return { server: { https, allowedHosts }, preview: { allowedHosts }, build: { target: 'es2022' } };
});
