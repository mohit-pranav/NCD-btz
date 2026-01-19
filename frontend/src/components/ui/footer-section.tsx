"use client"

import * as React from "react"
import Link from "next/link"
import { Github, Mail, MapPin, Phone, Sparkles, Twitter, Linkedin, Instagram } from "lucide-react"

export function Footerdemo() {
    return (
        <footer className="relative bg-gradient-to-b from-[#030014] via-[#050118] to-black text-white overflow-hidden">
            {/* Subtle Background Effects */}
            <div className="absolute top-0 left-1/3 w-[700px] h-[700px] bg-violet-600/3 rounded-full blur-[150px] pointer-events-none" />
            <div className="absolute bottom-0 right-1/3 w-[600px] h-[600px] bg-fuchsia-600/3 rounded-full blur-[150px] pointer-events-none" />

            {/* Top Border */}
            <div className="absolute top-0 left-0 right-0 h-px bg-gradient-to-r from-transparent via-violet-500/20 to-transparent" />

            <div className="relative container mx-auto px-6 sm:px-8 lg:px-12 py-16 lg:py-24">
                {/* Main Footer Grid */}
                <div className="grid gap-12 lg:gap-16 md:grid-cols-2 lg:grid-cols-4 mb-16">

                    {/* Brand & Description */}
                    <div className="lg:col-span-1 space-y-6">
                        <Link href="/" className="group flex items-center gap-3 w-fit transition-transform hover:scale-105 duration-300">
                            <span className="text-3xl">✦</span>
                            <span className="text-2xl font-bold tracking-tight bg-gradient-to-r from-white via-violet-200 to-white bg-clip-text text-transparent">
                                NCD INAI
                            </span>
                        </Link>
                        <p className="text-white/40 text-base leading-relaxed max-w-xs">
                            Build stunning websites in seconds with AI. No coding required.
                        </p>

                        {/* Social Icons */}
                        <div className="flex gap-3 pt-2">
                            {[
                                { icon: Twitter, label: "Twitter", href: "#" },
                                { icon: Github, label: "GitHub", href: "#" },
                                { icon: Linkedin, label: "LinkedIn", href: "#" },
                                { icon: Instagram, label: "Instagram", href: "#" },
                            ].map((social) => (
                                <a
                                    key={social.label}
                                    href={social.href}
                                    className="group p-3 rounded-xl bg-white/5 border border-white/10 hover:bg-violet-500/10 hover:border-violet-500/30 transition-all duration-300"
                                    aria-label={social.label}
                                >
                                    <social.icon className="h-5 w-5 text-white/40 group-hover:text-violet-400 transition-colors duration-300" />
                                </a>
                            ))}
                        </div>
                    </div>

                    {/* Quick Links */}
                    <div className="space-y-6">
                        <h3 className="text-lg font-semibold text-white/90">Quick Links</h3>
                        <nav className="space-y-3">
                            {[
                                { href: "/", label: "Home" },
                                { href: "/dashboard", label: "Dashboard" },
                                { href: "#features", label: "Features" },
                                { href: "/pricing", label: "Pricing" },
                            ].map((link) => (
                                <Link
                                    key={link.label}
                                    href={link.href}
                                    className="group flex items-center gap-2 text-white/40 hover:text-white transition-all duration-300 w-fit"
                                >
                                    <span className="w-0 h-px bg-violet-500 group-hover:w-4 transition-all duration-300" />
                                    <span className="text-sm">{link.label}</span>
                                </Link>
                            ))}
                        </nav>
                    </div>

                    {/* Contact Info */}
                    <div className="space-y-6">
                        <h3 className="text-lg font-semibold text-white/90">Get in Touch</h3>
                        <div className="space-y-4">
                            <div className="flex items-start gap-3 group">
                                <div className="p-2 rounded-lg bg-violet-500/10 group-hover:bg-violet-500/20 transition-all duration-300 mt-0.5">
                                    <MapPin className="h-4 w-4 text-violet-400" />
                                </div>
                                <div className="text-white/40 text-sm leading-relaxed">
                                    <p>123 Innovation Street</p>
                                    <p>Tech City, TC 12345</p>
                                </div>
                            </div>
                            <a href="tel:+1234567890" className="flex items-center gap-3 group text-white/40 hover:text-white transition-all duration-300 w-fit">
                                <div className="p-2 rounded-lg bg-violet-500/10 group-hover:bg-violet-500/20 transition-all duration-300">
                                    <Phone className="h-4 w-4 text-violet-400" />
                                </div>
                                <span className="text-sm">+1 (234) 567-890</span>
                            </a>
                            <a href="mailto:hello@ncdinai.com" className="flex items-center gap-3 group text-white/40 hover:text-white transition-all duration-300 w-fit">
                                <div className="p-2 rounded-lg bg-violet-500/10 group-hover:bg-violet-500/20 transition-all duration-300">
                                    <Mail className="h-4 w-4 text-violet-400" />
                                </div>
                                <span className="text-sm">hello@ncdinai.com</span>
                            </a>
                        </div>
                    </div>

                    {/* Newsletter */}
                    <div className="space-y-6">
                        <h3 className="text-lg font-semibold text-white/90">Stay Updated</h3>
                        <p className="text-white/40 text-sm leading-relaxed">
                            Get the latest updates and offers directly to your inbox.
                        </p>
                        <form className="relative group">
                            <input
                                type="email"
                                placeholder="Your email"
                                className="w-full px-4 py-3.5 pr-12 rounded-xl bg-white/5 border border-white/10 text-white text-sm placeholder:text-white/30 focus:outline-none focus:border-violet-500/50 focus:ring-2 focus:ring-violet-500/20 transition-all duration-300"
                            />
                            <button
                                type="submit"
                                className="absolute right-1.5 top-1/2 -translate-y-1/2 p-2.5 rounded-lg bg-gradient-to-r from-violet-600 to-fuchsia-600 hover:from-violet-500 hover:to-fuchsia-500 transition-all duration-300 shadow-lg shadow-violet-500/20"
                                aria-label="Subscribe"
                            >
                                <Mail className="h-4 w-4" />
                            </button>
                        </form>

                        {/* Badge */}
                        <div className="inline-flex items-center gap-2.5 px-4 py-2.5 rounded-full bg-gradient-to-r from-violet-600/10 to-fuchsia-600/10 border border-violet-500/20">
                            <Sparkles className="h-4 w-4 text-violet-400 animate-pulse" />
                            <span className="text-xs font-medium text-white/60">Powered by AI</span>
                        </div>
                    </div>
                </div>

                {/* Bottom Section */}
                <div className="pt-8 border-t border-white/5">
                    <div className="flex flex-col md:flex-row items-center justify-between gap-6">
                        <p className="text-sm text-white/30 text-center md:text-left">
                            © {new Date().getFullYear()} NCD INAI. All rights reserved.
                        </p>
                        <nav className="flex flex-wrap justify-center gap-6">
                            {[
                                { href: "/privacy", label: "Privacy" },
                                { href: "/terms", label: "Terms" },
                                { href: "/cookies", label: "Cookies" },
                            ].map((link) => (
                                <Link
                                    key={link.label}
                                    href={link.href}
                                    className="text-sm text-white/30 hover:text-white transition-all duration-300"
                                >
                                    {link.label}
                                </Link>
                            ))}
                        </nav>
                    </div>
                </div>
            </div>
        </footer>
    )
}
