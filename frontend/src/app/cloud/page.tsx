'use client';

import { useState, useEffect, useRef } from 'react';
import { useRouter } from 'next/navigation';
import { useUser, useAuth } from '@clerk/nextjs';
import styles from './cloud.module.css';
import * as api from '@/lib/api';
import type { StorageSummary } from '@/lib/api';

interface Asset {
    asset_id: string;
    file_name: string;
    file_type: string;
    r2_url: string;
    size_bytes: number;
    mime_type: string;
    created_at: string;
}

export default function CloudPage() {
    const router = useRouter();
    const { user, isLoaded: userLoaded } = useUser();

    const [storage, setStorage] = useState<StorageSummary | null>(null);
    const [assets, setAssets] = useState<Asset[]>([]);
    const [isLoading, setIsLoading] = useState(true);
    const [isUploading, setIsUploading] = useState(false);
    const [error, setError] = useState('');
    const [dragActive, setDragActive] = useState(false);
    const fileInputRef = useRef<HTMLInputElement>(null);

    const loadData = async () => {
        if (!userLoaded || !user) return;

        try {
            setIsLoading(true);
            const token = user.id;
            const [storageData, assetsData] = await Promise.all([
                api.getStorageSummary(token),
                api.getUserAssets(token)
            ]);
            setStorage(storageData);
            setAssets(assetsData.assets || []);
        } catch (err) {
            console.error('Failed to load cloud data:', err);
            setError('Failed to load cloud storage information.');
        } finally {
            setIsLoading(false);
        }
    };

    useEffect(() => {
        if (userLoaded) {
            if (!user) {
                router.push('/');
                return;
            }
            loadData();
        }
    }, [user, userLoaded, router]);

    const handleDrag = (e: React.DragEvent) => {
        e.preventDefault();
        e.stopPropagation();
        if (e.type === "dragenter" || e.type === "dragover") {
            setDragActive(true);
        } else if (e.type === "dragleave") {
            setDragActive(false);
        }
    };

    const handleDrop = async (e: React.DragEvent) => {
        e.preventDefault();
        e.stopPropagation();
        setDragActive(false);

        if (e.dataTransfer.files && e.dataTransfer.files[0]) {
            await uploadFile(e.dataTransfer.files[0]);
        }
    };

    const handleFileSelect = async (e: React.ChangeEvent<HTMLInputElement>) => {
        if (e.target.files && e.target.files[0]) {
            await uploadFile(e.target.files[0]);
        }
    };

    const uploadFile = async (file: File) => {
        // Validate file type
        const allowedTypes = ['image/jpeg', 'image/png', 'image/gif', 'image/webp', 'video/mp4', 'video/webm', 'video/quicktime'];
        if (!allowedTypes.includes(file.type)) {
            setError('Invalid file type. Allowed: JPG, PNG, GIF, WEBP, MP4, WEBM, MOV');
            return;
        }

        // Validate file size (50MB)
        const maxSize = 50 * 1024 * 1024;
        if (file.size > maxSize) {
            setError(`File too large. Maximum size: 50MB. Your file: ${(file.size / 1024 / 1024).toFixed(2)}MB`);
            return;
        }

        try {
            setIsUploading(true);
            setError('');
            const token = user!.id;
            await api.uploadAsset(token, file);
            await loadData(); // Reload data
        } catch (err: any) {
            console.error('Upload failed:', err);
            setError(err.message || 'Failed to upload file. Please try again.');
        } finally {
            setIsUploading(false);
            if (fileInputRef.current) {
                fileInputRef.current.value = '';
            }
        }
    };

    const handleDelete = async (assetId: string, fileName: string) => {
        if (!confirm(`Delete "${fileName}"?`)) return;

        try {
            const token = user!.id;
            await api.deleteAsset(token, assetId);
            await loadData(); // Reload data
        } catch (err) {
            console.error('Delete failed:', err);
            setError('Failed to delete asset.');
        }
    };

    const formatFileSize = (bytes: number) => {
        if (bytes < 1024) return bytes + ' B';
        if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(2) + ' KB';
        return (bytes / 1024 / 1024).toFixed(2) + ' MB';
    };

    const formatDate = (dateString: string) => {
        const date = new Date(dateString);
        return date.toLocaleDateString('en-US', {
            month: 'short',
            day: 'numeric',
            year: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
        });
    };

    if (!userLoaded || isLoading) {
        return (
            <div className={styles.loadingContainer}>
                <div className={styles.spinner}></div>
                <p>Loading Cloud Storage...</p>
            </div>
        );
    }

    return (
        <main className={styles.main}>
            <header className={styles.header}>
                <div className={styles.headerContent}>
                    <button onClick={() => router.back()} className={styles.backBtn}>
                        ← Back to Dashboard
                    </button>
                    <div className={styles.title}>Cloud Storage Manager</div>
                    <div style={{ width: 100 }}></div>
                </div>
            </header>

            <div className={styles.content}>
                {/* Storage Card */}
                {storage && (
                    <div className={styles.storageCard}>
                        <div className={styles.cardHeader}>
                            <div className={styles.cardIcon}>☁️</div>
                            <div className={styles.cardTitle}>
                                <h2>Your Cloud Space</h2>
                                <p>Manage your assets and project files</p>
                            </div>
                        </div>

                        <div className={styles.statsGrid}>
                            <div className={styles.statItem}>
                                <span className={styles.statLabel}>Storage Used</span>
                                <span className={styles.statValue}>{storage.storage_used_mb} MB</span>
                            </div>
                            <div className={styles.statItem}>
                                <span className={styles.statLabel}>Storage Limit</span>
                                <span className={styles.statValue}>{storage.storage_limit_mb} MB</span>
                            </div>
                        </div>

                        <div className={styles.usageSection}>
                            <div className={styles.barContainer}>
                                <div
                                    className={`${styles.usageBar} ${storage.is_at_limit ? styles.barCritical :
                                        storage.is_near_limit ? styles.barWarning : ''
                                        }`}
                                    style={{ width: `${Math.min(storage.usage_percentage, 100)}%` }}
                                />
                            </div>
                            <div className={styles.usageText}>
                                <span>{storage.storage_used_mb} MB used</span>
                                <span>{storage.storage_limit_mb} MB limit</span>
                            </div>
                        </div>
                    </div>
                )}

                {/* Upload Section */}
                <div className={styles.uploadSection}>
                    <div className={styles.sectionHeader}>
                        <h3>Upload Assets</h3>
                        <p>Images (JPG, PNG, GIF, WEBP) and Videos (MP4, WEBM, MOV) • Max 50MB</p>
                    </div>

                    <div
                        className={`${styles.dropZone} ${dragActive ? styles.dropZoneActive : ''}`}
                        onDragEnter={handleDrag}
                        onDragLeave={handleDrag}
                        onDragOver={handleDrag}
                        onDrop={handleDrop}
                        onClick={() => fileInputRef.current?.click()}
                    >
                        {isUploading ? (
                            <div className={styles.uploadingState}>
                                <div className={styles.spinner}></div>
                                <p>Uploading...</p>
                            </div>
                        ) : (
                            <>
                                <div className={styles.uploadIcon}>📁</div>
                                <p className={styles.uploadText}>
                                    <strong>Click to upload</strong> or drag and drop
                                </p>
                                <p className={styles.uploadHint}>
                                    Images and videos up to 50MB
                                </p>
                            </>
                        )}
                        <input
                            ref={fileInputRef}
                            type="file"
                            accept="image/jpeg,image/png,image/gif,image/webp,video/mp4,video/webm,video/quicktime"
                            onChange={handleFileSelect}
                            style={{ display: 'none' }}
                        />
                    </div>

                    {error && (
                        <div className={styles.errorMessage}>
                            ⚠️ {error}
                        </div>
                    )}
                </div>

                {/* Assets Gallery */}
                <div className={styles.assetList}>
                    <div className={styles.assetListHeader}>
                        <h3>Your Assets ({assets.length})</h3>
                    </div>

                    {assets.length === 0 ? (
                        <div className={styles.emptyState}>
                            <p>No assets uploaded yet.</p>
                            <p style={{ fontSize: '0.875rem', marginTop: '0.5rem' }}>
                                Upload images and videos to use in your projects.
                            </p>
                        </div>
                    ) : (
                        <div className={styles.assetsGrid}>
                            {assets.map((asset) => (
                                <div key={asset.asset_id} className={styles.assetCard}>
                                    <div className={styles.assetPreview}>
                                        {asset.file_type === 'image' ? (
                                            <img src={asset.r2_url} alt={asset.file_name} />
                                        ) : (
                                            <video src={asset.r2_url} controls />
                                        )}
                                    </div>
                                    <div className={styles.assetInfo}>
                                        <div className={styles.assetName} title={asset.file_name}>
                                            {asset.file_name}
                                        </div>
                                        <div className={styles.assetMeta}>
                                            <span>{formatFileSize(asset.size_bytes)}</span>
                                            <span>•</span>
                                            <span>{formatDate(asset.created_at)}</span>
                                        </div>
                                    </div>
                                    <div className={styles.assetActions}>
                                        <a
                                            href={asset.r2_url}
                                            target="_blank"
                                            rel="noopener noreferrer"
                                            className={styles.viewBtn}
                                            title="View in new tab"
                                        >
                                            👁️
                                        </a>
                                        <button
                                            onClick={() => handleDelete(asset.asset_id, asset.file_name)}
                                            className={styles.deleteBtn}
                                            title="Delete"
                                        >
                                            🗑️
                                        </button>
                                    </div>
                                </div>
                            ))}
                        </div>
                    )}
                </div>
            </div>
        </main>
    );
}
