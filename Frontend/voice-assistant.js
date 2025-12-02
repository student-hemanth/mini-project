class VoiceAssistant {
    constructor() {
        this.isListening = false;
        this.isSpeaking = false;
        this.recognition = null;
        this.synthesis = window.speechSynthesis;
        this.currentUtterance = null;
        
        // Voice settings
        this.voiceSettings = {
            rate: 0.9,
            pitch: 1.0,
            volume: 0.8,
            lang: 'en-US'
        };
        
        // Callbacks
        this.onSpeechStart = null;
        this.onSpeechEnd = null;
        this.onSpeechResult = null;
        this.onSpeechError = null;
        this.onSynthesisStart = null;
        this.onSynthesisEnd = null;
        
        this.initializeSpeechRecognition();
        this.initializeSpeechSynthesis();
    }
    
    initializeSpeechRecognition() {
        // Check for browser support
        if (!('webkitSpeechRecognition' in window) && !('SpeechRecognition' in window)) {
            console.warn('Speech recognition not supported in this browser');
            return;
        }
        
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        this.recognition = new SpeechRecognition();
        
        // Configure recognition
        this.recognition.continuous = false;
        this.recognition.interimResults = true;
        this.recognition.lang = this.voiceSettings.lang;
        this.recognition.maxAlternatives = 1;
        
        // Event listeners
        this.recognition.onstart = () => {
            this.isListening = true;
            console.log('Speech recognition started');
            if (this.onSpeechStart) this.onSpeechStart();
        };
        
        this.recognition.onresult = (event) => {
            let finalTranscript = '';
            let interimTranscript = '';
            
            for (let i = event.resultIndex; i < event.results.length; i++) {
                const transcript = event.results[i][0].transcript;
                
                if (event.results[i].isFinal) {
                    finalTranscript += transcript;
                } else {
                    interimTranscript += transcript;
                }
            }
            
            if (finalTranscript && this.onSpeechResult) {
                this.onSpeechResult(finalTranscript.trim(), false);
            } else if (interimTranscript && this.onSpeechResult) {
                this.onSpeechResult(interimTranscript.trim(), true);
            }
        };
        
        this.recognition.onerror = (event) => {
            console.error('Speech recognition error:', event.error);
            this.isListening = false;
            
            let errorMessage = 'Voice recognition error';
            switch (event.error) {
                case 'no-speech':
                    errorMessage = 'No speech detected. Please try again.';
                    break;
                case 'audio-capture':
                    errorMessage = 'Audio capture failed. Please check your microphone.';
                    break;
                case 'not-allowed':
                    errorMessage = 'Microphone permission denied. Please allow microphone access.';
                    break;
                case 'network':
                    errorMessage = 'Network error occurred. Please check your connection.';
                    break;
                case 'service-not-allowed':
                    errorMessage = 'Speech recognition service not allowed.';
                    break;
                default:
                    errorMessage = `Speech recognition error: ${event.error}`;
            }
            
            if (this.onSpeechError) this.onSpeechError(errorMessage);
        };
        
        this.recognition.onend = () => {
            this.isListening = false;
            console.log('Speech recognition ended');
            if (this.onSpeechEnd) this.onSpeechEnd();
        };
    }
    
    initializeSpeechSynthesis() {
        if (!this.synthesis) {
            console.warn('Speech synthesis not supported in this browser');
            return;
        }
        
        // Wait for voices to be loaded
        this.loadVoices();
        
        if (this.synthesis.onvoiceschanged !== undefined) {
            this.synthesis.onvoiceschanged = () => this.loadVoices();
        }
    }
    
    loadVoices() {
        const voices = this.synthesis.getVoices();
        console.log('Available voices:', voices.length);
        
        // Find preferred voice
        this.preferredVoice = this.findPreferredVoice(voices);
        console.log('Selected voice:', this.preferredVoice?.name || 'Default');
    }
    
    findPreferredVoice(voices) {
        // Priority order for voice selection
        const preferences = [
            // High-quality voices
            (voice) => voice.name.includes('Enhanced') || voice.name.includes('Premium'),
            (voice) => voice.name.includes('Neural') || voice.name.includes('Natural'),
            // English voices
            (voice) => voice.lang === 'en-US' && voice.name.includes('Female'),
            (voice) => voice.lang === 'en-US' && voice.name.includes('Male'),
            (voice) => voice.lang.startsWith('en-'),
            // Default voice
            (voice) => voice.default
        ];
        
        for (const preference of preferences) {
            const voice = voices.find(preference);
            if (voice) return voice;
        }
        
        return voices[0] || null;
    }
    
    async startListening() {
        if (!this.recognition) {
            throw new Error('Speech recognition not available');
        }
        
        if (this.isListening) {
            this.stopListening();
            return;
        }
        
        // Stop any ongoing speech
        this.stopSpeaking();
        
        try {
            // Request microphone permission first
            await this.requestMicrophonePermission();
            this.recognition.start();
        } catch (error) {
            throw new Error(`Failed to start voice recognition: ${error.message}`);
        }
    }
    
    stopListening() {
        if (this.recognition && this.isListening) {
            this.recognition.stop();
        }
    }
    
    async requestMicrophonePermission() {
        try {
            const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
            // Close the stream immediately, we just needed permission
            stream.getTracks().forEach(track => track.stop());
            return true;
        } catch (error) {
            throw new Error('Microphone permission required for voice input');
        }
    }
    
    speak(text, options = {}) {
        if (!this.synthesis) {
            console.warn('Speech synthesis not available');
            return Promise.resolve();
        }
        
        // Stop any current speech
        this.stopSpeaking();
        
        return new Promise((resolve, reject) => {
            const utterance = new SpeechSynthesisUtterance(text);
            this.currentUtterance = utterance;
            
            // Apply settings
            utterance.rate = options.rate || this.voiceSettings.rate;
            utterance.pitch = options.pitch || this.voiceSettings.pitch;
            utterance.volume = options.volume || this.voiceSettings.volume;
            utterance.lang = options.lang || this.voiceSettings.lang;
            
            // Set voice
            if (this.preferredVoice) {
                utterance.voice = this.preferredVoice;
            }
            
            // Event listeners
            utterance.onstart = () => {
                this.isSpeaking = true;
                console.log('Speech synthesis started');
                if (this.onSynthesisStart) this.onSynthesisStart();
            };
            
            utterance.onend = () => {
                this.isSpeaking = false;
                this.currentUtterance = null;
                console.log('Speech synthesis ended');
                if (this.onSynthesisEnd) this.onSynthesisEnd();
                resolve();
            };
            
            utterance.onerror = (event) => {
                this.isSpeaking = false;
                this.currentUtterance = null;
                console.error('Speech synthesis error:', event.error);
                reject(new Error(`Speech synthesis error: ${event.error}`));
            };
            
            // Start speaking
            this.synthesis.speak(utterance);
        });
    }
    
    stopSpeaking() {
        if (this.synthesis && this.isSpeaking) {
            this.synthesis.cancel();
            this.isSpeaking = false;
            this.currentUtterance = null;
        }
    }
    
    // Voice commands recognition
    processVoiceCommand(transcript) {
        const command = transcript.toLowerCase().trim();
        
        // Wake word detection
        if (this.containsWakeWord(command)) {
            const cleanCommand = this.removeWakeWords(command);
            return cleanCommand || transcript;
        }
        
        return transcript;
    }
    
    containsWakeWord(text) {
        const wakeWords = ['zuno', 'hey zuno', 'ok zuno', 'hello zuno'];
        return wakeWords.some(wake => text.includes(wake));
    }

    removeWakeWords(text) {
        const wakeWords = ['zuno', 'hey zuno', 'ok zuno', 'hello zuno'];
        let cleanText = text;

        for (const wake of wakeWords) {
            cleanText = cleanText.replace(wake, '').trim();
        }

        return cleanText;
    }
    
    // Voice settings management
    setVoiceSettings(settings) {
        this.voiceSettings = { ...this.voiceSettings, ...settings };
    }
    
    getVoiceSettings() {
        return { ...this.voiceSettings };
    }
    
    // Check capabilities
    isRecognitionSupported() {
        return !!(window.SpeechRecognition || window.webkitSpeechRecognition);
    }
    
    isSynthesisSupported() {
        return !!window.speechSynthesis;
    }
    
    getCapabilities() {
        return {
            recognition: this.isRecognitionSupported(),
            synthesis: this.isSynthesisSupported(),
            listening: this.isListening,
            speaking: this.isSpeaking
        };
    }
    
    // Event handlers setup
    onSpeechStarted(callback) {
        this.onSpeechStart = callback;
    }
    
    onSpeechEnded(callback) {
        this.onSpeechEnd = callback;
    }
    
    onSpeechReceived(callback) {
        this.onSpeechResult = callback;
    }
    
    onSpeechFailed(callback) {
        this.onSpeechError = callback;
    }
    
    onSynthesisStarted(callback) {
        this.onSynthesisStart = callback;
    }
    
    onSynthesisEnded(callback) {
        this.onSynthesisEnd = callback;
    }
    
    // Cleanup
    destroy() {
        this.stopListening();
        this.stopSpeaking();
        
        if (this.recognition) {
            this.recognition.onstart = null;
            this.recognition.onresult = null;
            this.recognition.onerror = null;
            this.recognition.onend = null;
        }
        
        this.recognition = null;
        this.synthesis = null;
        this.currentUtterance = null;
    }
}

// Voice Visualizer for audio feedback
class VoiceVisualizer {
    constructor(canvas) {
        this.canvas = canvas;
        this.ctx = canvas.getContext('2d');
        this.isActive = false;
        this.animationId = null;
        this.audioContext = null;
        this.analyser = null;
        this.dataArray = null;
        this.source = null;
        
        this.setupCanvas();
    }
    
    setupCanvas() {
        const parent = this.canvas.parentElement;
        const rect = parent.getBoundingClientRect();
        
        this.canvas.width = rect.width;
        this.canvas.height = rect.height;
        this.canvas.style.width = '100%';
        this.canvas.style.height = '100%';
        
        this.centerX = this.canvas.width / 2;
        this.centerY = this.canvas.height / 2;
    }
    
    async startVisualization() {
        if (this.isActive) return;
        
        try {
            // Get microphone access
            const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
            
            // Create audio context
            this.audioContext = new (window.AudioContext || window.webkitAudioContext)();
            this.analyser = this.audioContext.createAnalyser();
            this.source = this.audioContext.createMediaStreamSource(stream);
            
            this.analyser.fftSize = 256;
            this.analyser.smoothingTimeConstant = 0.8;
            
            const bufferLength = this.analyser.frequencyBinCount;
            this.dataArray = new Uint8Array(bufferLength);
            
            this.source.connect(this.analyser);
            
            this.isActive = true;
            this.animate();
            
        } catch (error) {
            console.error('Failed to start audio visualization:', error);
        }
    }
    
    stopVisualization() {
        if (!this.isActive) return;
        
        this.isActive = false;
        
        if (this.animationId) {
            cancelAnimationFrame(this.animationId);
            this.animationId = null;
        }
        
        if (this.source) {
            this.source.disconnect();
            this.source = null;
        }
        
        if (this.audioContext) {
            this.audioContext.close();
            this.audioContext = null;
        }
        
        this.analyser = null;
        this.dataArray = null;
        
        // Clear canvas
        this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);
    }
    
    animate() {
        if (!this.isActive) return;
        
        this.animationId = requestAnimationFrame(() => this.animate());
        
        if (this.analyser && this.dataArray) {
            this.analyser.getByteFrequencyData(this.dataArray);
            this.draw();
        }
    }
    
    draw() {
        // Clear canvas
        this.ctx.fillStyle = 'rgba(10, 10, 15, 0.1)';
        this.ctx.fillRect(0, 0, this.canvas.width, this.canvas.height);
        
        // Calculate average volume
        let sum = 0;
        for (let i = 0; i < this.dataArray.length; i++) {
            sum += this.dataArray[i];
        }
        const average = sum / this.dataArray.length;
        const intensity = average / 255;
        
        // Draw circular visualizer
        this.drawCircularWaves(intensity);
        
        // Draw frequency bars
        this.drawFrequencyBars();
    }
    
    drawCircularWaves(intensity) {
        const radius = 50 + intensity * 100;
        const numRings = 3;
        
        for (let ring = 0; ring < numRings; ring++) {
            const ringRadius = radius + ring * 20;
            const alpha = Math.max(0.1, intensity - ring * 0.2);
            
            this.ctx.beginPath();
            this.ctx.arc(this.centerX, this.centerY, ringRadius, 0, Math.PI * 2);
            this.ctx.strokeStyle = `rgba(0, 212, 255, ${alpha})`;
            this.ctx.lineWidth = 2;
            this.ctx.stroke();
        }
        
        // Inner core
        this.ctx.beginPath();
        this.ctx.arc(this.centerX, this.centerY, 30 + intensity * 20, 0, Math.PI * 2);
        this.ctx.fillStyle = `rgba(0, 255, 255, ${intensity})`;
        this.ctx.fill();
    }
    
    drawFrequencyBars() {
        const barCount = 64;
        const angleStep = (Math.PI * 2) / barCount;
        const baseRadius = 80;
        
        for (let i = 0; i < barCount; i++) {
            const angle = i * angleStep;
            const barHeight = (this.dataArray[i] || 0) / 4;
            
            const x1 = this.centerX + Math.cos(angle) * baseRadius;
            const y1 = this.centerY + Math.sin(angle) * baseRadius;
            const x2 = this.centerX + Math.cos(angle) * (baseRadius + barHeight);
            const y2 = this.centerY + Math.sin(angle) * (baseRadius + barHeight);
            
            this.ctx.beginPath();
            this.ctx.moveTo(x1, y1);
            this.ctx.lineTo(x2, y2);
            this.ctx.strokeStyle = `hsl(${200 + barHeight}, 100%, 50%)`;
            this.ctx.lineWidth = 3;
            this.ctx.stroke();
        }
    }
    
    handleResize() {
        this.setupCanvas();
    }
}

// Export for use in main script
if (typeof module !== 'undefined' && module.exports) {
    module.exports = { VoiceAssistant, VoiceVisualizer };
}