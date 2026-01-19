'use client';

import { useCallback, useState } from 'react';
import { useRouter } from 'next/navigation';
import styles from './page.module.css';

import * as api from '@/lib/api';
import { useUser } from '@clerk/nextjs';

import { GradientDots } from '@/components/ui/gradient-dots';
import { Navbar } from '@/components/ui/mini-navbar';
import { Footerdemo } from '@/components/ui/footer-section';
import { StaggerTestimonials } from '@/components/ui/stagger-testimonials';
import { ZapInput } from '@/components/ui/zap-input';

const QUICK_EXAMPLES = [
  'E-commerce Store',
  'Personal Portfolio',
  'Restaurant Website',
  'SaaS Landing Page',
];

const FEATURES = [
  {
    icon: '🧠',
    title: 'AI-Driven Intelligence',
    desc: 'Understands intent, industry, and structure to generate purpose-built websites.',
  },
  {
    icon: '🎨',
    title: 'Design-First Output',
    desc: 'Modern layouts, clean UI systems, and customizable themes by default.',
  },
  {
    icon: '📱',
    title: 'Fully Responsive',
    desc: 'Optimized for desktop, tablet, and mobile—out of the box.',
  },
  {
    icon: '⚡',
    title: 'Performance Optimized',
    desc: 'Lean, production-grade code with fast load times.',
  },
  {
    icon: '🔒',
    title: 'Secure by Design',
    desc: 'Best-practice security patterns and HTTPS-ready builds.',
  },
  {
    icon: '📊',
    title: 'Scalable Foundation',
    desc: 'Built to grow—analytics, integrations, and hosting ready.',
  },
];

export default function Home() {
  const router = useRouter();
  const { user } = useUser();

  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = useCallback(
    async (prompt: string) => {
      if (!prompt.trim()) {
        setError('Please describe what you want to build.');
        return;
      }

      setIsLoading(true);
      setError(null);

      try {
        // Create session with user ID and vision
        const session = await api.createSession(user?.id, prompt);

        // Process intent immediately so builder skips Intent step
        await api.processIntent(session.session_id, prompt);

        // Redirect to builder - will load directly to Questions step
        router.push(`/builder/${session.session_id}`);
      } catch (err) {
        console.error(err);
        setError('Failed to generate website. Please try again.');
      } finally {
        setIsLoading(false);
      }
    },
    [router, user]
  );


  return (
    <main className={styles.main}>
      {/* HEADER / NAVBAR */}
      <Navbar />

      {/* HERO WITH GRADIENT DOTS */}
      <section className="relative min-h-screen w-full flex flex-col items-center justify-center overflow-hidden">
        {/* Animated Background */}
        <GradientDots
          duration={20}
          colorCycleDuration={8}
          backgroundColor="#0a0a0a"
          className="z-0"
        />

        {/* Hero Content */}
        <div className="relative z-10 flex flex-col items-center justify-center px-6 py-20 text-center w-full max-w-4xl mx-auto">
          <h1 className="text-5xl md:text-7xl font-extrabold text-white mb-6 tracking-tight">
            Build Websites
            <span className="block bg-gradient-to-r from-purple-400 via-pink-500 to-red-500 bg-clip-text text-transparent">
              with AI
            </span>
          </h1>

          <p className="text-lg md:text-xl text-gray-400 mb-12 max-w-2xl">
            From idea to production-ready website in seconds.
          </p>

          {/* ZAP INPUT - Matching Reference Design */}
          <div className="w-full max-w-3xl px-4">
            <ZapInput
              placeholder="Describe your website idea..."
              onSubmit={handleSubmit}
              isLoading={isLoading}
            />
          </div>

          {/* Error Message */}
          {error && (
            <p className="mt-6 text-red-400 text-sm">{error}</p>
          )}

          {/* Loading Indicator */}
          {isLoading && (
            <div className="mt-8 flex items-center gap-3 text-white">
              <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
              <span>Creating your website...</span>
            </div>
          )}
        </div>
      </section>

      {/* FEATURES */}
      <section id="features" className={styles.features}>
        <header className={styles.sectionHeader}>
          <h2 className={styles.sectionTitle}>
            <span className={styles.gradient}>Why This Builder Wins</span>
          </h2>
          <p className={styles.sectionSubtitle}>
            Everything you need to launch fast—and scale confidently.
          </p>
        </header>

        <div className={styles.featureGrid}>
          {FEATURES.map((feature, index) => (
            <article key={index} className={styles.featureCard}>
              <div className={styles.featureCardGlow} />
              <div className={styles.featureIcon}>{feature.icon}</div>
              <h3 className={styles.featureTitle}>{feature.title}</h3>
              <p className={styles.featureDesc}>{feature.desc}</p>
            </article>
          ))}
        </div>
      </section>

      {/* TESTIMONIALS */}
      <StaggerTestimonials />

      {/* FOOTER */}
      <Footerdemo />
    </main>
  );
}
