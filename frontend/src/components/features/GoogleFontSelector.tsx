'use client';

import React, { useState, useEffect } from 'react';
import { ChevronDown } from 'lucide-react';
import styles from './GoogleFontSelector.module.css';

export interface FontInfo {
    family: string;
    category: string;
    variants: string[];
    subsets: string[];
}

interface GoogleFontSelectorProps {
    fonts: FontInfo[];
    selectedFont: string;
    onSelect: (fontFamily: string) => void;
    isLoading?: boolean;
}

/**
 * Google Font selector dropdown with font preview.
 */
export function GoogleFontSelector({
    fonts,
    selectedFont,
    onSelect,
    isLoading = false
}: GoogleFontSelectorProps) {
    const [isOpen, setIsOpen] = useState(false);
    const [loadedFonts, setLoadedFonts] = useState<Set<string>>(new Set());

    // Load font CSS when dropdown opens
    useEffect(() => {
        if (isOpen && fonts.length > 0) {
            fonts.forEach(font => {
                if (!loadedFonts.has(font.family)) {
                    const link = document.createElement('link');
                    link.href = `https://fonts.googleapis.com/css2?family=${font.family.replace(' ', '+')}:wght@400;500;600;700&display=swap`;
                    link.rel = 'stylesheet';
                    document.head.appendChild(link);
                    setLoadedFonts(prev => new Set([...prev, font.family]));
                }
            });
        }
    }, [isOpen, fonts, loadedFonts]);

    return (
        <div className={styles.fontSelector}>
            <label className={styles.label}>📝 Font Family</label>

            <button
                className={`${styles.trigger} ${isOpen ? styles.open : ''}`}
                onClick={() => setIsOpen(!isOpen)}
                disabled={isLoading}
            >
                <span
                    className={styles.selectedFont}
                    style={{ fontFamily: selectedFont }}
                >
                    {selectedFont}
                </span>
                <ChevronDown
                    size={18}
                    className={`${styles.arrow} ${isOpen ? styles.rotated : ''}`}
                />
            </button>

            {isOpen && (
                <div className={styles.dropdown}>
                    {fonts.map((font) => (
                        <button
                            key={font.family}
                            className={`${styles.option} ${selectedFont === font.family ? styles.selected : ''}`}
                            onClick={() => {
                                onSelect(font.family);
                                setIsOpen(false);
                            }}
                            style={{ fontFamily: font.family }}
                        >
                            <span className={styles.fontName}>{font.family}</span>
                            <span className={styles.fontCategory}>{font.category}</span>
                        </button>
                    ))}
                </div>
            )}
        </div>
    );
}

export default GoogleFontSelector;
