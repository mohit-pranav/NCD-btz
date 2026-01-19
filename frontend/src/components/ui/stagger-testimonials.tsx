"use client"

import React, { useState, useEffect } from 'react';
import { ChevronLeft, ChevronRight } from 'lucide-react';
import { cn } from '@/lib/utils';

const SQRT_5000 = Math.sqrt(5000);

const testimonials = [
    {
        tempId: 0,
        testimonial: "My favorite website builder. We launched our site 5x faster with NCD INAI.",
        by: "Alex, CEO at TechCorp",
        imgSrc: "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=150&h=150&fit=crop&crop=face"
    },
    {
        tempId: 1,
        testimonial: "The AI understands exactly what I want. Generated a perfect landing page in under 60 seconds!",
        by: "Sarah, Founder at StartupLab",
        imgSrc: "https://images.unsplash.com/photo-1494790108377-be9c29b29330?w=150&h=150&fit=crop&crop=face"
    },
    {
        tempId: 2,
        testimonial: "I was skeptical about AI website builders, but NCD INAI blew my mind. Absolutely stunning results.",
        by: "Michael, CTO at DevStudio",
        imgSrc: "https://images.unsplash.com/photo-1472099645785-5658abf4ff4e?w=150&h=150&fit=crop&crop=face"
    },
    {
        tempId: 3,
        testimonial: "No more expensive designers or waiting weeks. Our entire team now uses NCD INAI.",
        by: "Emma, Marketing Director at GrowthCo",
        imgSrc: "https://images.unsplash.com/photo-1438761681033-6461ffad8d80?w=150&h=150&fit=crop&crop=face"
    },
    {
        tempId: 4,
        testimonial: "The code quality is production-ready. I couldn't believe it was AI-generated!",
        by: "David, Lead Developer at CodeBase",
        imgSrc: "https://images.unsplash.com/photo-1500648767791-00dcc994a43e?w=150&h=150&fit=crop&crop=face"
    },
    {
        tempId: 5,
        testimonial: "From idea to live website in minutes. This is the future of web development.",
        by: "Lisa, Entrepreneur",
        imgSrc: "https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=150&h=150&fit=crop&crop=face"
    },
    {
        tempId: 6,
        testimonial: "The responsive designs are flawless. Works perfectly on every device.",
        by: "James, UX Designer at PixelPerfect",
        imgSrc: "https://images.unsplash.com/photo-1506794778202-cad84cf45f1d?w=150&h=150&fit=crop&crop=face"
    },
    {
        tempId: 7,
        testimonial: "I've recommended NCD INAI to all my clients. It's a game-changer for small businesses.",
        by: "Rachel, Digital Consultant",
        imgSrc: "https://images.unsplash.com/photo-1544005313-94ddf0286df2?w=150&h=150&fit=crop&crop=face"
    },
    {
        tempId: 8,
        testimonial: "The speed is unreal. What used to take weeks now takes minutes.",
        by: "Kevin, Product Manager at FastTrack",
        imgSrc: "https://images.unsplash.com/photo-1519345182560-3f2917c472ef?w=150&h=150&fit=crop&crop=face"
    },
    {
        tempId: 9,
        testimonial: "Best investment we've made this year. The ROI is incredible.",
        by: "Amanda, CFO at ScaleUp",
        imgSrc: "https://images.unsplash.com/photo-1487412720507-e7ab37603c6f?w=150&h=150&fit=crop&crop=face"
    }
];

interface TestimonialCardProps {
    position: number;
    testimonial: typeof testimonials[0];
    handleMove: (steps: number) => void;
    cardSize: number;
}

const TestimonialCard: React.FC<TestimonialCardProps> = ({
    position,
    testimonial,
    handleMove,
    cardSize
}) => {
    const isCenter = position === 0;

    return (
        <div
            onClick={() => handleMove(position)}
            className={cn(
                "absolute left-1/2 top-1/2 cursor-pointer border-2 p-8 transition-all duration-500 ease-out",
                isCenter
                    ? "z-10 bg-gradient-to-br from-violet-600 via-fuchsia-600 to-pink-600 text-white border-violet-400/50"
                    : "z-0 bg-[#0e0e12] text-white/90 border-white/10 hover:border-violet-500/50"
            )}
            style={{
                width: cardSize,
                height: cardSize,
                clipPath: `polygon(50px 0%, calc(100% - 50px) 0%, 100% 50px, 100% 100%, calc(100% - 50px) 100%, 50px 100%, 0 100%, 0 0)`,
                transform: `
          translate(-50%, -50%) 
          translateX(${(cardSize / 1.5) * position}px)
          translateY(${isCenter ? -65 : position % 2 ? 15 : -15}px)
          rotate(${isCenter ? 0 : position % 2 ? 2.5 : -2.5}deg)
        `,
                boxShadow: isCenter
                    ? "0px 8px 0px 4px rgba(139, 92, 246, 0.3), 0 25px 50px -12px rgba(139, 92, 246, 0.25)"
                    : "0px 0px 0px 0px transparent"
            }}
        >
            <span
                className={cn(
                    "absolute block origin-top-right rotate-45",
                    isCenter ? "bg-violet-400/50" : "bg-white/10"
                )}
                style={{
                    right: -2,
                    top: 48,
                    width: SQRT_5000,
                    height: 2
                }}
            />
            <img
                src={testimonial.imgSrc}
                alt={`${testimonial.by.split(',')[0]}`}
                className="mb-4 h-14 w-12 rounded-lg object-cover object-top ring-2 ring-white/20"
                style={{
                    boxShadow: "3px 3px 0px rgba(0,0,0,0.3)"
                }}
            />
            <h3 className={cn(
                "text-base sm:text-lg font-medium leading-relaxed",
                isCenter ? "text-white" : "text-white/80"
            )}>
                &ldquo;{testimonial.testimonial}&rdquo;
            </h3>
            <p className={cn(
                "absolute bottom-8 left-8 right-8 mt-2 text-sm font-medium",
                isCenter ? "text-white/90" : "text-violet-400"
            )}>
                — {testimonial.by}
            </p>
        </div>
    );
};

export const StaggerTestimonials: React.FC = () => {
    const [cardSize, setCardSize] = useState(365);
    const [testimonialsList, setTestimonialsList] = useState(testimonials);

    const handleMove = (steps: number) => {
        const newList = [...testimonialsList];
        if (steps > 0) {
            for (let i = steps; i > 0; i--) {
                const item = newList.shift();
                if (!item) return;
                newList.push({ ...item, tempId: Math.random() });
            }
        } else {
            for (let i = steps; i < 0; i++) {
                const item = newList.pop();
                if (!item) return;
                newList.unshift({ ...item, tempId: Math.random() });
            }
        }
        setTestimonialsList(newList);
    };

    useEffect(() => {
        const updateSize = () => {
            const { matches } = window.matchMedia("(min-width: 640px)");
            setCardSize(matches ? 365 : 290);
        };

        updateSize();
        window.addEventListener("resize", updateSize);
        return () => window.removeEventListener("resize", updateSize);
    }, []);

    return (
        <section className="relative w-full overflow-hidden bg-gradient-to-b from-[#030014] via-[#0a0118] to-[#030014] py-20">
            {/* Background Effects */}
            <div className="absolute top-1/4 left-1/4 w-[600px] h-[600px] bg-violet-600/5 rounded-full blur-[120px] pointer-events-none" />
            <div className="absolute bottom-1/4 right-1/4 w-[500px] h-[500px] bg-fuchsia-600/5 rounded-full blur-[120px] pointer-events-none" />

            {/* Section Header */}
            <div className="text-center mb-16 px-4">
                <h2 className="text-4xl sm:text-5xl font-bold mb-4">
                    <span className="bg-gradient-to-r from-violet-400 via-fuchsia-400 to-pink-400 bg-clip-text text-transparent">
                        Loved by Creators
                    </span>
                </h2>
                <p className="text-white/50 text-lg mx-auto">
                    Join thousands of satisfied users who have transformed their ideas into stunning websites
                </p>
            </div>

            {/* Testimonials Carousel */}
            <div
                className="relative w-full"
                style={{ height: 500 }}
            >
                {testimonialsList.map((testimonial, index) => {
                    const position = testimonialsList.length % 2
                        ? index - (testimonialsList.length + 1) / 2
                        : index - testimonialsList.length / 2;
                    return (
                        <TestimonialCard
                            key={testimonial.tempId}
                            testimonial={testimonial}
                            handleMove={handleMove}
                            position={position}
                            cardSize={cardSize}
                        />
                    );
                })}

                {/* Navigation Buttons */}
                <div className="absolute bottom-0 left-1/2 flex -translate-x-1/2 gap-3">
                    <button
                        onClick={() => handleMove(-1)}
                        className={cn(
                            "flex h-14 w-14 items-center justify-center rounded-full transition-all duration-300",
                            "bg-white/5 border-2 border-white/10 hover:bg-violet-500/20 hover:border-violet-500/50 text-white/70 hover:text-white",
                            "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-violet-500 focus-visible:ring-offset-2 focus-visible:ring-offset-[#030014]"
                        )}
                        aria-label="Previous testimonial"
                    >
                        <ChevronLeft className="w-6 h-6" />
                    </button>
                    <button
                        onClick={() => handleMove(1)}
                        className={cn(
                            "flex h-14 w-14 items-center justify-center rounded-full transition-all duration-300",
                            "bg-white/5 border-2 border-white/10 hover:bg-violet-500/20 hover:border-violet-500/50 text-white/70 hover:text-white",
                            "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-violet-500 focus-visible:ring-offset-2 focus-visible:ring-offset-[#030014]"
                        )}
                        aria-label="Next testimonial"
                    >
                        <ChevronRight className="w-6 h-6" />
                    </button>
                </div>
            </div>
        </section>
    );
};
