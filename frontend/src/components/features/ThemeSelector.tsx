'use client';

import React from 'react';
import { RefreshCw, Check } from 'lucide-react';
import styles from './ThemeSelector.module.css';

export interface ThemeColors {
    primaryColor: string;
    secondaryColor: string;
    accentColor: string;
    backgroundColor: string;
    textColor: string;
}

export interface ThemeOption {
    id: string;
    name: string;
    colors: ThemeColors;
    mood: string;
    isDark?: boolean;
}

interface ThemeSelectorProps {
    themes: ThemeOption[];
    selectedTheme: ThemeOption | null;
    onSelect: (theme: ThemeOption) => void;
    onRefresh: () => void;
    isLoading?: boolean;
}

/**
 * Theme selector component with visual theme cards.
 */
export function ThemeSelector({
    themes,
    selectedTheme,
    onSelect,
    onRefresh,
    isLoading = false
}: ThemeSelectorProps) {
    return (
        <div className={styles.themeSelector}>
            <div className={styles.header}>
                <h3>🎨 Choose a Theme</h3>
                <button
                    className={styles.refreshBtn}
                    onClick={onRefresh}
                    disabled={isLoading}
                    title="Get new themes"
                >
                    <RefreshCw size={18} className={isLoading ? styles.spinning : ''} />
                    New Options
                </button>
            </div>

            <div className={styles.themesGrid}>
                {themes.map((theme) => (
                    <button
                        key={theme.id}
                        className={`${styles.themeCard} ${selectedTheme?.id === theme.id ? styles.selected : ''}`}
                        onClick={() => onSelect(theme)}
                    >
                        <div className={styles.colorPreview}>
                            <div
                                className={styles.colorBar}
                                style={{ backgroundColor: theme.colors.primaryColor }}
                            />
                            <div
                                className={styles.colorBar}
                                style={{ backgroundColor: theme.colors.secondaryColor }}
                            />
                            <div
                                className={styles.colorBar}
                                style={{ backgroundColor: theme.colors.accentColor }}
                            />
                        </div>
                        <div className={styles.themeInfo}>
                            <span className={styles.themeName}>{theme.name}</span>
                            <span className={styles.themeMood}>{theme.mood}</span>
                        </div>
                        {selectedTheme?.id === theme.id && (
                            <div className={styles.checkmark}>
                                <Check size={16} />
                            </div>
                        )}
                    </button>
                ))}
            </div>
        </div>
    );
}

export default ThemeSelector;
