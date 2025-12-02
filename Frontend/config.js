// ZUNO Frontend Configuration

const ZUNO_CONFIG = {
    // Backend API URL
    // Change this if your backend is running on a different host/port
    API_URL: 'http://localhost:5000/api',
    
    // API Endpoints
    ENDPOINTS: {
        CHAT: '/chat',
        VOICE: '/voice',
        TASKS: '/tasks',
        HEALTH: '/health'
    },
    
    // Feature flags
    FEATURES: {
        ENABLE_BACKEND: true,  // Set to false to use offline mode only
        ENABLE_EMAIL: true,
        ENABLE_TASK_PRIORITIZATION: true,
        ENABLE_VOICE_SYNTHESIS: true,
        ENABLE_VOICE_RECOGNITION: true
    },
    
    // Voice settings
    VOICE: {
        RATE: 0.9,
        PITCH: 1.0,
        VOLUME: 0.8,
        LANG: 'en-US'
    },
    
    // Notification settings
    NOTIFICATIONS: {
        DURATION: 3000,  // milliseconds
        POSITION: 'top-right'
    },
    
    // Chat settings
    CHAT: {
        MAX_HISTORY: 100,  // Maximum number of messages to store
        TYPING_DELAY: 1000  // Delay for typing indicator
    }
};

// Make config globally available
window.ZUNO_CONFIG = ZUNO_CONFIG;
