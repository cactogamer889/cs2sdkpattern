/** @type {import('next').NextConfig} */
const nextConfig = {
  // Use default .next output for Vercel (static export breaks routes-manifest)
  images: { unoptimized: true },
};

export default nextConfig;
