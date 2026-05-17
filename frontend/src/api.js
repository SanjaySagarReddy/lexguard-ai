// Central API config — reads from VITE_API_URL env variable
// In dev: http://localhost:8000  (set in .env.local)
// In prod: your Cloud Run URL   (set in .env.production)
const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export default API_URL;
