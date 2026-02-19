import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000';

const client = axios.create({
    baseURL: API_BASE_URL,
    headers: {
        'Content-Type': 'application/json',
    },
});

export const api = {
    getHealth: () => client.get('/health'),
    getStats: () => client.get('/stats'),
    listUploads: (limit = 50) => client.get(`/uploads?limit=${limit}`),
    getTrace: (id: number) => client.get(`/trace/${id}`),
    getResult: (id: number) => client.get(`/results/${id}`),

    moderateText: (text: string) => client.post('/moderate/text', { text }),

    moderateImage: (file: File, onProgress?: (percent: number) => void) => {
        const formData = new FormData();
        formData.append('file', file);
        return client.post('/moderate/image', formData, {
            headers: { 'Content-Type': 'multipart/form-data' },
            onUploadProgress: (progressEvent) => {
                if (progressEvent.total) {
                    const percent = Math.round((progressEvent.loaded * 100) / progressEvent.total);
                    onProgress?.(percent);
                }
            },
        });
    },

    moderateVideo: (file: File, onProgress?: (percent: number) => void) => {
        const formData = new FormData();
        formData.append('file', file);
        return client.post('/moderate/video', formData, {
            headers: { 'Content-Type': 'multipart/form-data' },
            onUploadProgress: (progressEvent) => {
                if (progressEvent.total) {
                    const percent = Math.round((progressEvent.loaded * 100) / progressEvent.total);
                    onProgress?.(percent);
                }
            },
        });
    },
};
