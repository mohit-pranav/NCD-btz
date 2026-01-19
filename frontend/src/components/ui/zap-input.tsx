'use client';

import React, { useState, useRef, useEffect } from 'react';
import { Paperclip, Command, Send, ShoppingCart, User, Utensils, Rocket } from 'lucide-react';

interface ZapInputProps {
    placeholder?: string;
    onSubmit?: (text: string) => void;
    isLoading?: boolean;
    quickExamples?: { icon: React.ReactNode; label: string; prompt: string }[];
}

const DEFAULT_EXAMPLES = [
    { icon: <ShoppingCart className="w-4 h-4" />, label: 'E-commerce Store', prompt: 'A modern e-commerce store with product listings, cart, and checkout' },
    { icon: <User className="w-4 h-4" />, label: 'Personal Portfolio', prompt: 'A sleek personal portfolio showcasing my work and skills' },
    { icon: <Utensils className="w-4 h-4" />, label: 'Restaurant Website', prompt: 'A beautiful restaurant website with menu and reservations' },
    { icon: <Rocket className="w-4 h-4" />, label: 'SaaS Landing Page', prompt: 'A high-converting SaaS landing page with pricing and features' },
];

export function ZapInput({
    placeholder = "Describe your website idea...",
    onSubmit,
    isLoading = false,
    quickExamples = DEFAULT_EXAMPLES
}: ZapInputProps) {
    const [value, setValue] = useState('');
    const textareaRef = useRef<HTMLTextAreaElement>(null);

    // Auto-resize textarea
    useEffect(() => {
        if (textareaRef.current) {
            textareaRef.current.style.height = 'auto';
            textareaRef.current.style.height = `${Math.min(textareaRef.current.scrollHeight, 200)}px`;
        }
    }, [value]);

    const handleSubmit = () => {
        if (value.trim() && onSubmit && !isLoading) {
            onSubmit(value.trim());
            setValue('');
        }
    };

    const handleKeyDown = (e: React.KeyboardEvent) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            handleSubmit();
        }
    };

    const handleExampleClick = (prompt: string) => {
        setValue(prompt);
        // Focus the textarea
        if (textareaRef.current) {
            textareaRef.current.focus();
        }
    };

    return (
        <div className="w-full flex flex-col items-center gap-6">
            {/* Title */}
            <p className="text-gray-400 text-sm tracking-wide">
                Type a command or ask a question
            </p>

            {/* Main Input Container */}
            <div className="w-full max-w-2xl relative group">
                {/* Gradient Border Glow Effect */}
                <div className="absolute -inset-[1px] bg-gradient-to-r from-purple-500/20 via-pink-500/20 to-purple-500/20 rounded-2xl blur-sm opacity-60 group-hover:opacity-100 transition-opacity" />

                {/* Input Box */}
                <div className="relative bg-[#1a1a1f] rounded-2xl border border-white/10 overflow-hidden">
                    {/* Textarea - More padding from edges */}
                    <textarea
                        ref={textareaRef}
                        value={value}
                        onChange={(e) => setValue(e.target.value)}
                        onKeyDown={handleKeyDown}
                        placeholder={placeholder}
                        disabled={isLoading}
                        rows={2}
                        className="w-full bg-transparent text-white placeholder-gray-500 px-8 pt-6 pb-4 resize-none outline-none text-base min-h-[80px]"
                        style={{ maxHeight: '200px', height: '80px', paddingLeft: '20px' }}
                    />

                    {/* Bottom Bar - More padding from edges */}
                    <div className="flex items-center justify-between px-6 pb-5">
                        {/* Left Icons - More padding & spacing */}
                        <div className="flex items-center gap-3">
                            <button
                                type="button"
                                className="p-3 rounded-xl bg-white/5 hover:bg-white/10 text-gray-400 hover:text-white transition-colors"
                                title="Attach file"
                            >
                                <Paperclip className="w-5 h-5" />
                            </button>
                            <button
                                type="button"
                                className="p-3 rounded-xl bg-white/5 hover:bg-white/10 text-gray-400 hover:text-white transition-colors"
                                title="Commands"
                            >
                                <Command className="w-5 h-5" />
                            </button>
                        </div>

                        {/* Send Button - BIGGER with margin */}
                        <button
                            type="button"
                            onClick={handleSubmit}
                            disabled={isLoading || !value.trim()}
                            className="flex items-center gap-2.5 px-6 py-3 rounded-xl bg-gradient-to-r from-violet-600 to-fuchsia-600 text-white font-semibold hover:from-violet-500 hover:to-fuchsia-500 transition-all disabled:opacity-50 disabled:cursor-not-allowed shadow-lg shadow-violet-500/25"
                        >
                            {isLoading ? (
                                <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                            ) : (
                                <Send className="w-5 h-5" />
                            )}
                            <span className="text-base">Send</span>
                        </button>
                    </div>
                </div>
            </div>

            {/* Quick Examples - Click to fill input */}
            <div className="flex flex-wrap items-center justify-center gap-3">
                {quickExamples.map((example, index) => (
                    <button
                        key={index}
                        type="button"
                        onClick={() => handleExampleClick(example.prompt)}
                        className="flex items-center gap-2 px-5 py-2.5 rounded-full bg-white/5 border border-white/10 text-gray-300 text-sm font-medium hover:bg-white/10 hover:text-white hover:border-white/20 transition-all"
                    >
                        {example.icon}
                        {example.label}
                    </button>
                ))}
            </div>

            {/* Hint */}
            <p className="text-gray-500 text-xs">
                Click an example above or type your own idea, then press Enter
            </p>
        </div>
    );
}
