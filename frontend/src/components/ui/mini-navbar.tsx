"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { SignInButton, SignUpButton, SignedIn, SignedOut, UserButton } from "@clerk/nextjs";

export function Navbar() {
    const [isOpen, setIsOpen] = useState(false);
    const [scrolled, setScrolled] = useState(false);

    useEffect(() => {
        const onScroll = () => setScrolled(window.scrollY > 20);
        window.addEventListener("scroll", onScroll);
        return () => window.removeEventListener("scroll", onScroll);
    }, []);

    return (
        <header className="fixed top-6 left-1/2 -translate-x-1/2 z-50">
            <div className={`flex items-center gap-2 px-2 py-2 rounded-full border border-white/10 backdrop-blur-md transition-all duration-300 ${scrolled ? "bg-black/80 scale-[0.97] shadow-lg shadow-black/30" : "bg-white/5"}`}>

                {/* LOGO */}
                <Link href="/" className="flex items-center gap-2 shrink-0 px-4 py-2 rounded-full hover:bg-white/10 transition-all duration-300">
                    <span className="text-xl bg-gradient-to-r from-violet-400 to-fuchsia-400 bg-clip-text text-transparent drop-shadow-[0_0_12px_rgba(168,85,247,0.6)]">
                        ✦
                    </span>
                    <span className="hidden sm:inline text-sm font-semibold tracking-tight bg-gradient-to-r from-white to-white/70 bg-clip-text text-transparent">
                        NCD INAI
                    </span>
                </Link>

                {/* DIVIDER */}
                <div className="hidden md:block h-6 w-px bg-white/10" />

                {/* DESKTOP NAV */}
                <nav className="hidden md:flex items-center gap-1">
                    <a href="#features" className="px-4 py-2 rounded-full text-sm font-medium text-white/70 hover:text-white hover:bg-white/10 transition-all duration-300">
                        Features
                    </a>
                    <Link href="/pricing" className="px-4 py-2 rounded-full text-sm font-medium text-white/70 hover:text-white hover:bg-white/10 transition-all duration-300">
                        Pricing
                    </Link>
                </nav>

                {/* DIVIDER */}
                <div className="hidden sm:block h-6 w-px bg-white/10" />

                {/* AUTH BUTTONS DESKTOP */}
                <div className="hidden sm:flex items-center gap-2">
                    <SignedOut>
                        <SignInButton mode="modal">
                            <button className="px-5 py-2.5 text-sm font-medium text-white/80 hover:text-white hover:bg-white/10 rounded-full transition-all duration-300">
                                Sign In
                            </button>
                        </SignInButton>
                        <SignUpButton mode="modal">
                            <button className="px-5 py-2.5 text-sm font-semibold text-white bg-gradient-to-r from-violet-600 to-fuchsia-600 rounded-full hover:scale-105 transition-all duration-300 shadow-[0_0_30px_rgba(168,85,247,0.35)]">
                                Get Started
                            </button>
                        </SignUpButton>
                    </SignedOut>

                    <SignedIn>
                        <Link href="/dashboard" className="px-4 py-2 rounded-full text-sm font-medium text-white/70 hover:text-white hover:bg-white/10 transition-all duration-300">
                            Dashboard
                        </Link>
                        <UserButton afterSignOutUrl="/" appearance={{ elements: { avatarBox: "w-9 h-9 ring-3 ring-violet-500/30 hover:ring-violet-500/60 transition-all" } }} />
                    </SignedIn>
                </div>

                {/* MOBILE MENU BUTTON */}
                <button className="sm:hidden flex items-center justify-center w-10 h-10 text-white/70 hover:text-white rounded-full hover:bg-white/10 transition-all" onClick={() => setIsOpen(!isOpen)} aria-label="Toggle Menu">
                    {isOpen ? (
                        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M6 18L18 6M6 6l12 12" />
                        </svg>
                    ) : (
                        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M4 6h16M4 12h16M4 18h16" />
                        </svg>
                    )}
                </button>
            </div>

            {/* MOBILE DROPDOWN */}
            {isOpen && (
                <div className="absolute top-full left-0 right-0 mt-3 p-4 rounded-2xl border border-white/10 bg-black/95 backdrop-blur-xl sm:hidden animate-in fade-in zoom-in-95 slide-in-from-top-3 duration-300">
                    <nav className="flex flex-col gap-1 mb-4">
                        <a href="#features" className="py-3 rounded-xl text-sm font-medium text-center text-white/70 hover:text-white hover:bg-white/10 transition-all">
                            Features
                        </a>
                        <Link href="/pricing" className="py-3 rounded-xl text-sm font-medium text-center text-white/70 hover:text-white hover:bg-white/10 transition-all">
                            Pricing
                        </Link>
                    </nav>

                    <div className="flex flex-col gap-2 pt-3 border-t border-white/10">
                        <SignedOut>
                            <SignInButton mode="modal">
                                <button className="w-full py-3 text-sm font-medium text-white/80 rounded-xl hover:bg-white/10 transition-all">
                                    Sign In
                                </button>
                            </SignInButton>
                            <SignUpButton mode="modal">
                                <button className="w-full py-3 text-sm font-semibold text-white bg-gradient-to-r from-violet-600 to-fuchsia-600 rounded-xl shadow-[0_0_25px_rgba(168,85,247,0.35)]">
                                    Get Started
                                </button>
                            </SignUpButton>
                        </SignedOut>

                        <SignedIn>
                            <Link href="/dashboard" className="w-full py-3 text-sm font-semibold text-center text-white bg-gradient-to-r from-violet-600 to-fuchsia-600 rounded-xl">
                                Go to Dashboard
                            </Link>
                        </SignedIn>
                    </div>
                </div>
            )}
        </header>
    );
}
