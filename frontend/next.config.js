/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  env: { QV_API_BASE: process.env.QV_API_BASE || "http://localhost:8000" },
};
module.exports = nextConfig;
