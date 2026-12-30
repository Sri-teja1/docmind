// Configure VITE_API_BASE_URL at build time when deploying remotely.
export const API_BASE = (import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000').replace(/\/$/, '')
