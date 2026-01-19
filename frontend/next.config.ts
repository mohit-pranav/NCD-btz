import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  /* config options here */
  reactCompiler: true,  // ✅ React 19 compiler for optimization
  turbopack: {},         // ✅ Fast bundler

  // Allow cross-origin requests from ngrok tunnel during development
  // allowedDevOrigins: ['georgianne-brisant-anderson.ngrok-free.dev'],

  // 🚀 OPTIMIZATION: Package import optimization
  experimental: {
    optimizePackageImports: ['lucide-react', '@monaco-editor/react', 'framer-motion'],
  },

  // Production optimizations
  compress: true,  // Enable gzip compression
  poweredByHeader: false,  // Remove X-Powered-By header

  webpack: (config, { isServer }) => {
    // Monaco Editor webpack configuration for fonts
    config.module.rules.push({
      test: /\.ttf$/,
      type: 'asset/resource',
    });

    // 🚀 OPTIMIZATION: Code splitting for Monaco Editor (lazy load)
    if (!isServer) {
      config.optimization.splitChunks = {
        chunks: 'all',
        cacheGroups: {
          // Monaco Editor bundle (lazy loaded)
          monaco: {
            test: /[\\/]node_modules[\\/]@monaco-editor/,
            name: 'monaco-editor',
            priority: 10,
            reuseExistingChunk: true,
          },
          // Lucide React icons
          lucide: {
            test: /[\\/]node_modules[\\/]lucide-react/,
            name: 'lucide-icons',
            priority: 9,
            reuseExistingChunk: true,
          },
          // Framer Motion animations
          framer: {
            test: /[\\/]node_modules[\\/]framer-motion/,
            name: 'framer-motion',
            priority: 8,
            reuseExistingChunk: true,
          },
          // Clerk auth (used on most pages)
          clerk: {
            test: /[\\/]node_modules[\\/]@clerk/,
            name: 'clerk-auth',
            priority: 7,
            reuseExistingChunk: true,
          },
          // Common vendor chunks
          vendor: {
            test: /[\\/]node_modules[\\/]/,
            name: 'vendor',
            priority: 5,
            reuseExistingChunk: true,
          },
        },
      };
    }

    return config;
  },
};

export default nextConfig;
