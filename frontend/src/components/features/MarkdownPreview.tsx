'use client';

import React from 'react';
import styles from './MarkdownPreview.module.css';

interface MarkdownPreviewProps {
    content: string;
    className?: string;
}

/**
 * Simple Markdown preview component.
 * Parses basic markdown syntax for display.
 */
export function MarkdownPreview({ content, className = '' }: MarkdownPreviewProps) {
    // Parse markdown to HTML (simple implementation)
    const parseMarkdown = (md: string): string => {
        let html = md;

        // Escape HTML first
        html = html.replace(/</g, '&lt;').replace(/>/g, '&gt;');

        // Headers (h1-h3)
        html = html.replace(/^### (.+)$/gm, '<h3>$1</h3>');
        html = html.replace(/^## (.+)$/gm, '<h2>$1</h2>');
        html = html.replace(/^# (.+)$/gm, '<h1>$1</h1>');

        // Bold
        html = html.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');

        // Italic
        html = html.replace(/\*(.+?)\*/g, '<em>$1</em>');

        // Bullet lists
        html = html.replace(/^- (.+)$/gm, '<li>$1</li>');
        html = html.replace(/(<li>.*<\/li>\n?)+/g, '<ul>$&</ul>');

        // Horizontal rule
        html = html.replace(/^---$/gm, '<hr />');

        // Line breaks
        html = html.replace(/\n\n/g, '</p><p>');
        html = html.replace(/\n/g, '<br />');

        // Wrap in paragraph if not already structured
        if (!html.startsWith('<')) {
            html = '<p>' + html + '</p>';
        }

        return html;
    };

    return (
        <div
            className={`${styles.markdownPreview} ${className}`}
            dangerouslySetInnerHTML={{ __html: parseMarkdown(content) }}
        />
    );
}

export default MarkdownPreview;
