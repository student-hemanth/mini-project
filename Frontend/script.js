class ZunoApp {
    constructor() {
        this.currentInterface = 'loading';
        this.voiceAssistant = null;
        this.voiceVisualizer = null;
        this.particleSystem = null;
        this.chatHistory = [];
        this.isInitialized = false;
        this.currentTheme = 'dark';
        this.apiUrl = window.ZUNO_CONFIG?.API_URL || 'http://localhost:5000/api';
        
        this.init();
    }
    
    async init() {
        console.log('Initializing NOVA...');
        
        // Wait for DOM to be fully loaded
        if (document.readyState === 'loading') {
            document.addEventListener('DOMContentLoaded', () => this.setup());
        } else {
            await this.setup();
        }
    }
    
    async setup() {
        try {
            // Start loading sequence
            await this.showLoadingSequence();
            
            // Initialize components
            this.initializeVoiceAssistant();
            this.initializeVoiceVisualizer();
            this.initializeParticleSystem();
            this.setupEventListeners();
            this.loadUserPreferences();
            
            // Show main interface
            this.showMainInterface();
            
            this.isInitialized = true;
            console.log('NOVA initialized successfully');
            
            this.showNotification('NOVA is ready to assist you!', 'success');
            
        } catch (error) {
            console.error('Failed to initialize NOVA:', error);
            this.showNotification('Failed to initialize NOVA. Please refresh the page.', 'error');
        }
    }
    
    async showLoadingSequence() {
        const loadingMessages = [
            'Initializing neural networks...',
            'Loading voice recognition...',
            'Calibrating audio systems...',
            'Connecting AI modules...',
            'NOVA ready!'
        ];
        
        const loadingSubtitle = document.getElementById('loading-screen')?.querySelector('.loading-subtitle');
        const progressBar = document.querySelector('.loading-progress');
        
        for (let i = 0; i < loadingMessages.length; i++) {
            if (loadingSubtitle) {
                loadingSubtitle.textContent = loadingMessages[i];
            }
            if (progressBar) {
                progressBar.style.width = `${((i + 1) / loadingMessages.length) * 100}%`;
            }
            await this.delay(800);
        }
        
        await this.delay(500);
    }
    
    initializeVoiceAssistant() {
        this.voiceAssistant = new VoiceAssistant();
        
        // Set up voice callbacks
        this.voiceAssistant.onSpeechStarted(() => {
            console.log('Voice input started');
            this.updateVoiceButton(true);
            this.showVoiceInterface();
            if (this.voiceVisualizer) {
                this.voiceVisualizer.startVisualization();
            }
        });
        
        this.voiceAssistant.onSpeechEnded(() => {
            console.log('Voice input ended');
            this.updateVoiceButton(false);
            this.hideVoiceInterface();
            if (this.voiceVisualizer) {
                this.voiceVisualizer.stopVisualization();
            }
        });
        
        this.voiceAssistant.onSpeechReceived(async (transcript, isInterim) => {
            console.log('Speech received:', transcript, isInterim ? '(interim)' : '(final)');
            
            if (!isInterim) {
                const processedCommand = this.voiceAssistant.processVoiceCommand(transcript);
                await this.handleVoiceCommand(processedCommand);
            } else {
                this.updateVoiceStatus(`"${transcript}"`);
            }
        });
        
        this.voiceAssistant.onSpeechFailed((error) => {
            console.error('Voice recognition failed:', error);
            this.showNotification(error, 'error');
            this.hideVoiceInterface();
            this.updateVoiceButton(false);
        });
        
        this.voiceAssistant.onSynthesisStarted(() => {
            console.log('Speech synthesis started');
            this.updateStatusMessage('Speaking...');
            
            // Add visual feedback when speaking
            const orbCore = document.querySelector('.orb-core');
            if (orbCore) {
                orbCore.classList.add('speaking');
            }
        });
        
        this.voiceAssistant.onSynthesisEnded(() => {
            console.log('Speech synthesis ended');
            this.updateStatusMessage('Ready to assist you');
            
            // Remove visual feedback
            const orbCore = document.querySelector('.orb-core');
            if (orbCore) {
                orbCore.classList.remove('speaking');
            }
        });
    }
    
    initializeVoiceVisualizer() {
        const canvas = document.getElementById('visualizer-canvas');
        if (canvas) {
            this.voiceVisualizer = new VoiceVisualizer(canvas);
            
            // Handle window resize
            window.addEventListener('resize', () => {
                if (this.voiceVisualizer) {
                    this.voiceVisualizer.handleResize();
                }
            });
        }
    }
    
    initializeParticleSystem() {
        const canvas = document.getElementById('visualizer-canvas');
        if (canvas && window.ParticleSystem) {
            this.particleSystem = new ParticleSystem(canvas);
            this.particleSystem.start();
        }
    }
    
    setupEventListeners() {
        // Voice button
        const voiceBtn = document.getElementById('voice-btn');
        if (voiceBtn) {
            voiceBtn.addEventListener('click', () => this.handleVoiceButtonClick());
        }

        // Chat button in main input section
        const chatBtn = document.getElementById('chat-btn');
        if (chatBtn) {
            chatBtn.addEventListener('click', () => {
                this.showChatInterface();
            });
        }
        
        // Send button
        const sendBtn = document.getElementById('send-btn');
        if (sendBtn) {
            sendBtn.addEventListener('click', () => this.handleSendMessage());
        }
        
        // Text input
        const textInput = document.getElementById('text-input');
        if (textInput) {
            textInput.addEventListener('input', (e) => this.handleTextInputChange(e.target.value));
            textInput.addEventListener('keypress', (e) => {
                if (e.key === 'Enter' && !e.shiftKey) {
                    e.preventDefault();
                    this.handleSendMessage();
                }
            });
        }
        
        // Quick action buttons
        document.querySelectorAll('.quick-action-btn[data-action]').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const action = e.currentTarget.dataset.action;
                this.handleQuickAction(action);
            });
        });
        
        // Chat history button
        const chatHistoryBtn = document.getElementById('chat-history-btn');
        if (chatHistoryBtn) {
            chatHistoryBtn.addEventListener('click', () => this.showChatInterface());
        }
        
        // Theme toggle
        const themeToggle = document.getElementById('theme-toggle');
        if (themeToggle) {
            themeToggle.addEventListener('click', () => this.toggleTheme());
        }
        
        // Settings button
        const settingsBtn = document.getElementById('settings-btn');
        if (settingsBtn) {
            settingsBtn.addEventListener('click', () => this.showSettings());
        }
        
        // Voice interface controls
        const stopVoiceBtn = document.getElementById('stop-voice-btn');
        if (stopVoiceBtn) {
            stopVoiceBtn.addEventListener('click', () => this.stopVoiceInput());
        }
        
        // Chat interface controls
        const backBtn = document.getElementById('back-btn');
        if (backBtn) {
            backBtn.addEventListener('click', () => this.showMainInterface());
        }
        
        const clearChatBtn = document.getElementById('clear-chat-btn');
        if (clearChatBtn) {
            clearChatBtn.addEventListener('click', () => this.clearChatHistory());
        }
        
        const chatSendBtn = document.getElementById('chat-send-btn');
        if (chatSendBtn) {
            chatSendBtn.addEventListener('click', () => this.handleChatSend());
        }
        
        const chatInput = document.getElementById('chat-input');
        if (chatInput) {
            chatInput.addEventListener('keypress', (e) => {
                if (e.key === 'Enter' && !e.shiftKey) {
                    e.preventDefault();
                    this.handleChatSend();
                }
            });
        }
        
        // Keyboard shortcuts
        document.addEventListener('keydown', (e) => this.handleKeyboardShortcuts(e));
        
        // Pulse orb click
        const pulseOrb = document.getElementById('pulse-orb');
        if (pulseOrb) {
            pulseOrb.addEventListener('click', () => this.handleVoiceButtonClick());
        }

        // Sidebar and navbar interactions
        this.setupSidebarAndNavbar();
    }


    setupSidebarAndNavbar() {
        const sidebar = document.getElementById('sidebar');
        const sidebarOverlay = document.getElementById('sidebarOverlay');
        const mobileMenuBtn = document.getElementById('mobileMenuBtn');
        const sidebarOpenBtn = document.getElementById('sidebar-open-btn');
        const closeSidebarBtn = document.getElementById('closeSidebar');
        const profile = document.getElementById('nav-profile');
        const profileMenu = document.getElementById('profile-menu');

        const openSidebar = () => {
            sidebar?.classList.add('open');
            sidebarOverlay?.classList.add('active');
        };

        const closeSidebar = () => {
            sidebar?.classList.remove('open');
            sidebarOverlay?.classList.remove('active');
        };

        mobileMenuBtn?.addEventListener('click', openSidebar);
        sidebarOpenBtn?.addEventListener('click', openSidebar);
        closeSidebarBtn?.addEventListener('click', closeSidebar);
        sidebarOverlay?.addEventListener('click', closeSidebar);

        // Sidebar submenu toggles - only one active at a time
        document.querySelectorAll('#sidebar .nav-category .category-header').forEach(header => {
            header.addEventListener('click', () => {
                const allCategories = document.querySelectorAll('#sidebar .nav-category');
                const parentCategory = header.parentElement;

                allCategories.forEach(category => {
                    if (category !== parentCategory) {
                        category.classList.remove('active');
                    }
                });

                parentCategory.classList.toggle('active');
            });
        });

        // Profile dropdown
        if (profile && profileMenu) {
            profile.addEventListener('click', (e) => {
                e.stopPropagation();
                const isVisible = profileMenu.style.display === 'block';
                profileMenu.style.display = isVisible ? 'none' : 'block';
            });
            document.addEventListener('click', () => {
                profileMenu.style.display = 'none';
            });
        }

        // Navbar link activation
        document.querySelectorAll('.nav-link').forEach(link => {
            link.addEventListener('click', (e) => {
                e.preventDefault();
                document.querySelectorAll('.nav-link').forEach(l => l.classList.remove('active'));
                link.classList.add('active');
            });
        });
    }
    
    handleVoiceButtonClick() {
        if (!this.voiceAssistant) {
            this.showNotification('Voice assistant not available', 'error');
            return;
        }
        
        if (!this.voiceAssistant.isRecognitionSupported()) {
            this.showNotification('Voice recognition not supported in this browser', 'error');
            return;
        }
        
        if (this.voiceAssistant.isListening) {
            this.stopVoiceInput();
        } else {
            this.startVoiceInput();
        }
    }
    
    async startVoiceInput() {
        try {
            this.updateStatusMessage('Starting voice input...');
            await this.voiceAssistant.startListening();
        } catch (error) {
            console.error('Failed to start voice input:', error);
            this.showNotification(error.message, 'error');
        }
    }
    
    stopVoiceInput() {
        if (this.voiceAssistant) {
            this.voiceAssistant.stopListening();
        }
    }
    
    async handleVoiceCommand(command) {
        if (!command || command.trim().length === 0) {
            this.showNotification('No command received', 'warning');
            return;
        }
        
        console.log('Processing voice command:', command);
        await this.sendMessage(command, true);
    }
    
    handleTextInputChange(value) {
        const sendBtn = document.getElementById('send-btn');
        const voiceBtn = document.getElementById('voice-btn');
        
        if (value.trim().length > 0) {
            sendBtn?.classList.remove('d-none');
            voiceBtn?.classList.add('d-none');
        } else {
            sendBtn?.classList.add('d-none');
            voiceBtn?.classList.remove('d-none');
        }
    }
    
    handleSendMessage() {
        const textInput = document.getElementById('text-input');
        const message = textInput?.value.trim();
        
        if (!message) return;
        
        this.sendMessage(message, false);
        textInput.value = '';
        this.handleTextInputChange('');
    }
    
    handleChatSend() {
        const chatInput = document.getElementById('chat-input');
        const message = chatInput?.value.trim();
        
        if (!message) return;
        
        this.sendMessage(message, false);
        chatInput.value = '';
    }
    
    async sendMessage(message, isVoiceInput = false) {
        try {
            // Add user message to chat
            this.addMessageToChat('user', message);
            
            // Update status
            this.updateStatusMessage('Thinking...');
            
            // Show typing indicator in chat if chat interface is visible
            if (this.currentInterface === 'chat') {
                this.showTypingIndicator();
            }
            
            let responseText = '';
            let action = 'chat';
            
            if (this.currentInterface === 'chat') {
                // Route chat interface messages to backend API for full Gemini + prioritization support
                try {
                    const resp = await fetch(`${this.apiUrl}/chat`, {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ message })
                    });
                    if (!resp.ok) throw new Error('Server error');
                    const data = await resp.json();
                    responseText = data.response || 'Sorry, I encountered an error. Please try again.';
                    action = data.action || 'chat';
                } catch (apiErr) {
                    console.warn('Backend unavailable, falling back to offline response.', apiErr);
                    responseText = this.getFallbackAIResponse(message) + '\n\n(Note: Using offline mode. Backend server may be unavailable.)';
                    action = 'chat';
                }
            } else {
                // Main interface: keep lightweight local responses
                responseText = await AIResponses.getResponse(message);
            }
            
            // Remove typing indicator
            this.hideTypingIndicator();
            
            // Add AI response to chat
            this.addMessageToChat('assistant', responseText);
            
            // Update status
            this.updateStatusMessage('Ready to assist you');
            
            // Optional notifications for actions
            if (action === 'email_sent') {
                this.showNotification('Email sent successfully!', 'success');
            } else if (action === 'task_prioritized') {
                this.showNotification('Task prioritized!', 'success');
            }
            
            // Speak response if it was a voice input and synthesis is available
            if (isVoiceInput && this.voiceAssistant && this.voiceAssistant.isSynthesisSupported()) {
                try {
                    const cleanResponse = this.cleanTextForSpeech(responseText);
                    await this.voiceAssistant.speak(cleanResponse);
                } catch (speechError) {
                    console.error('Failed to speak response:', speechError);
                }
            }
            
        } catch (error) {
            console.error('Error processing message:', error);
            this.hideTypingIndicator();
            this.updateStatusMessage('Error processing request');
            this.showNotification('Failed to process your request. Please try again.', 'error');
            
            // Add error message to chat
            this.addMessageToChat('assistant', 'I apologize, but I encountered an error processing your request. Please try again.');
        }
    }
    
    cleanTextForSpeech(text) {
        // Remove markdown formatting and clean text for speech synthesis
        return text
            .replace(/\*\*(.*?)\*\*/g, '$1') // Remove bold markdown
            .replace(/\*(.*?)\*/g, '$1') // Remove italic markdown
            .replace(/`(.*?)`/g, '$1') // Remove code markdown
            .replace(/#{1,6}\s/g, '') // Remove headers
            .replace(/\n/g, ' ') // Replace newlines with spaces
            .replace(/\s+/g, ' ') // Normalize whitespace
            .trim();
    }
    
    handleQuickAction(action) {
        const actionMessages = {
            weather: "What's the weather like today?",
            time: "What time is it?",
            joke: "Tell me a joke"
        };
        
        const message = actionMessages[action];
        if (message) {
            this.sendMessage(message, false);
        }
    }
    
    addMessageToChat(sender, message) {
        const chatMessage = {
            sender,
            message,
            timestamp: new Date().toISOString(),
            id: Date.now() + Math.random()
        };
        
        this.chatHistory.push(chatMessage);
        this.saveChatHistory();
        
        // Update chat UI if chat interface is visible
        if (this.currentInterface === 'chat') {
            this.renderChatMessage(chatMessage);
            this.scrollChatToBottom();
        }
    }
    
    renderChatMessage(chatMessage) {
        const chatMessages = document.getElementById('chat-messages');
        if (!chatMessages) return;
        
        const messageElement = this.createMessageElement(chatMessage);
        chatMessages.appendChild(messageElement);
    }
    
    createMessageElement(chatMessage) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message-item ${chatMessage.sender === 'user' ? 'user-message' : ''} fade-in`;
        
        const avatar = document.createElement('div');
        avatar.className = `message-avatar ${chatMessage.sender === 'user' ? 'user-avatar' : 'assistant-avatar'}`;
        avatar.innerHTML = chatMessage.sender === 'user' 
            ? '<i class="bi bi-person-fill"></i>' 
            : '<img src="assets/logo.png" alt="" style="height: 30px;">';
        
        const bubble = document.createElement('div');
        bubble.className = 'message-bubble';
        if (chatMessage.sender !== 'user') {
            bubble.classList.add('assistant-bubble');
        }
        
        const messageText = document.createElement('div');
        messageText.innerHTML = this.formatMessageContent(chatMessage.message);
        
        const timeSpan = document.createElement('span');
        timeSpan.className = 'message-time';
        timeSpan.textContent = this.formatTime(new Date(chatMessage.timestamp));
        
        bubble.appendChild(messageText);
        bubble.appendChild(timeSpan);
        
        messageDiv.appendChild(avatar);
        messageDiv.appendChild(bubble);
        
        return messageDiv;
    }

    formatMessageContent(message) {
        // Check if this is a prioritized task list
        if (message.includes('**Recommended Priority Order:**') || 
            message.includes("I've analyzed and prioritized") ||
            message.includes('I\'ve analyzed and prioritized')) {
            return this.formatPriorityTaskList(message);
        }
        
        // Regular message formatting
        let formatted = message;
        
        // Bold text
        formatted = formatted.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
        
        // Italic text
        formatted = formatted.replace(/_([^_]+)_/g, '<em>$1</em>');
        
        // Convert newlines to <br>
        formatted = formatted.replace(/\n/g, '<br>');
        
        return formatted;
    }
    
    formatPriorityTaskList(message) {
        console.log('Formatting priority task list. Message:', message);
        
        let html = '<div class="priority-list-container">';
        
        // Add header if present
        if (message.includes("I've analyzed and prioritized") || message.includes('I\'ve analyzed and prioritized')) {
            const headerMatch = message.match(/✨[^📋]*/);
            if (headerMatch) {
                const headerText = headerMatch[0].trim();
                html += `<div class="priority-list-header">${headerText}</div>`;
            }
        }
        
        // Section header
        html += '<div class="priority-header">📋 Recommended Priority Order</div>';
        
        const lines = message.split('\n');
        let currentTask = null;
        let currentReason = null;
        
        for (let i = 0; i < lines.length; i++) {
            const line = lines[i].trim();
            
            const taskMatch = line.match(/^\*\*(\d+)\.\s*(🔴|🟠|🟢)\s*([^*]+)\*\*/);
            
            if (taskMatch) {
                if (currentTask) {
                    const priorityClass = currentTask.emoji === '🔴' ? 'priority-red' : 
                                         currentTask.emoji === '🟠' ? 'priority-orange' : 'priority-green';
                    
                    html += `
                        <div class="priority-task-item ${priorityClass}">
                            <div class="task-number-emoji">${currentTask.number}. ${currentTask.emoji}</div>
                            <div class="task-content">
                                <div class="task-name">${currentTask.name}</div>
                                <div class="task-reason">${currentReason || ''}</div>
                            </div>
                        </div>`;
                }
                
                currentTask = {
                    number: taskMatch[1],
                    emoji: taskMatch[2],
                    name: taskMatch[3].trim()
                };
                currentReason = null;
            }
            else if (line.startsWith('_') && line.endsWith('_')) {
                currentReason = line.substring(1, line.length - 1).trim();
            }
            else if (line.includes('**') && line.includes('_')) {
                const inlineMatch = line.match(/\*\*(\d+)\.\s*(🔴|🟠|🟢)\s*([^*]+)\*\*\s*_([^_]+)_/);
                if (inlineMatch) {
                    const [, number, emoji, taskName, reason] = inlineMatch;
                    const priorityClass = emoji === '🔴' ? 'priority-red' : 
                                         emoji === '🟠' ? 'priority-orange' : 'priority-green';
                    
                    html += `
                        <div class="priority-task-item ${priorityClass}">
                            <div class="task-number-emoji">${number}. ${emoji}</div>
                            <div class="task-content">
                                <div class="task-name">${taskName.trim()}</div>
                                <div class="task-reason">${reason.trim()}</div>
                            </div>
                        </div>`;
                    
                    currentTask = null;
                    currentReason = null;
                }
            }
        }
        
        if (currentTask) {
            const priorityClass = currentTask.emoji === '🔴' ? 'priority-red' : 
                                 currentTask.emoji === '🟠' ? 'priority-orange' : 'priority-green';
            
            html += `
                <div class="priority-task-item ${priorityClass}">
                    <div class="task-number-emoji">${currentTask.number}. ${currentTask.emoji}</div>
                    <div class="task-content">
                        <div class="task-name">${currentTask.name}</div>
                        <div class="task-reason">${currentReason || ''}</div>
                    </div>
                </div>`;
        }
        
        const tipMatch = message.match(/💡\s*Tip:\s*([^\n]+)/);
        if (tipMatch) {
            html += `<div class="priority-tip">💡 <strong>Tip:</strong> ${tipMatch[1]}</div>`;
        }
        
        html += '</div>';
        return html;
    }

    getFallbackAIResponse(message) {
        const lowerMessage = message.toLowerCase();
        if (lowerMessage.includes('hello') || lowerMessage.includes('hi') || lowerMessage.includes('hey')) {
            return "Hello! I'm NOVA, your AI assistant. How can I help you today?";
        }
        if (lowerMessage.includes('thank')) {
            return "You're welcome! I'm always here to help.";
        }
        return "I'm here to help you with your academic journey! I can assist with study tips, assignment planning, career guidance, and more. What would you like to know?";
    }
    
    showTypingIndicator() {
        const chatMessages = document.getElementById('chat-messages');
        if (!chatMessages || document.querySelector('.typing-indicator-message')) return;
        
        const typingDiv = document.createElement('div');
        typingDiv.className = 'message-item typing-indicator-message';
        typingDiv.innerHTML = `
            <div class="message-avatar assistant-avatar">
                <i class="bi bi-cpu-fill"></i>
            </div>
            <div class="message-bubble assistant-bubble">
                <div class="typing-indicator">
                    <div class="typing-dot"></div>
                    <div class="typing-dot"></div>
                    <div class="typing-dot"></div>
                </div>
            </div>
        `;
        
        chatMessages.appendChild(typingDiv);
        this.scrollChatToBottom();
    }
    
    hideTypingIndicator() {
        const typingIndicator = document.querySelector('.typing-indicator-message');
        if (typingIndicator) {
            typingIndicator.remove();
        }
    }
    
    scrollChatToBottom() {
        const chatMessages = document.getElementById('chat-messages');
        if (chatMessages) {
            chatMessages.scrollTop = chatMessages.scrollHeight;
        }
    }
    
    // Interface Management
    showMainInterface() {
        this.hideAllInterfaces();
        const mainInterface = document.getElementById('main-interface');
        if (mainInterface) {
            mainInterface.classList.remove('d-none');
            mainInterface.classList.add('fade-in');
        }
        this.currentInterface = 'main';
        
        // Start particle system if available
        if (this.particleSystem && !this.particleSystem.isRunning) {
            this.particleSystem.start();
        }
    }
    
    showVoiceInterface() {
        const voiceInterface = document.getElementById('voice-interface');
        if (voiceInterface) {
            voiceInterface.classList.remove('d-none');
            voiceInterface.classList.add('fade-in');
        }
        this.updateVoiceStatus('Listening...');
    }
    
    hideVoiceInterface() {
        const voiceInterface = document.getElementById('voice-interface');
        if (voiceInterface) {
            voiceInterface.classList.add('d-none');
            voiceInterface.classList.remove('fade-in');
        }
    }
    
    showChatInterface() {
        this.hideAllInterfaces();
        const chatInterface = document.getElementById('chat-interface');
        if (chatInterface) {
            chatInterface.classList.remove('d-none');
            chatInterface.classList.add('fade-in');
        }
        this.currentInterface = 'chat';
        this.renderChatHistory();
        this.scrollChatToBottom();
        
        // Stop particle system to save resources
        if (this.particleSystem && this.particleSystem.isRunning) {
            this.particleSystem.stop();
        }
    }
    
    hideAllInterfaces() {
        const interfaces = ['loading-screen', 'main-interface', 'voice-interface', 'chat-interface'];
        interfaces.forEach(id => {
            const element = document.getElementById(id);
            if (element) {
                element.classList.add('d-none');
                element.classList.remove('fade-in');
            }
        });
    }
    
    renderChatHistory() {
        const chatMessages = document.getElementById('chat-messages');
        if (!chatMessages) return;
        
        // Clear existing messages except welcome message
        const welcomeMessage = chatMessages.querySelector('.welcome-message');
        chatMessages.innerHTML = '';
        if (welcomeMessage) {
            chatMessages.appendChild(welcomeMessage);
        }
        
        // Render chat history
        this.chatHistory.forEach(chatMessage => {
            this.renderChatMessage(chatMessage);
        });
    }
    
    clearChatHistory() {
        if (confirm('Are you sure you want to clear the chat history?')) {
            this.chatHistory = [];
            AIResponses.clearConversationHistory();
            this.saveChatHistory();
            this.renderChatHistory();
            this.showNotification('Chat history cleared', 'info');
        }
    }
    
    // UI Updates
    updateStatusMessage(message) {
        const statusElement = document.getElementById('status-message');
        if (statusElement) {
            statusElement.textContent = message;
        }
    }
    
    updateVoiceStatus(status) {
        const voiceStatus = document.getElementById('voice-status');
        if (voiceStatus) {
            voiceStatus.textContent = status;
        }
    }
    
    updateVoiceButton(isListening) {
        const voiceBtn = document.getElementById('voice-btn');
        const pulseOrb = document.getElementById('pulse-orb');
        
        if (isListening) {
            voiceBtn?.classList.add('listening');
            pulseOrb?.classList.add('listening');
        } else {
            voiceBtn?.classList.remove('listening');
            pulseOrb?.classList.remove('listening');
        }
    }
    
    // Theme Management
    toggleTheme() {
        this.currentTheme = this.currentTheme === 'dark' ? 'light' : 'dark';
        document.body.setAttribute('data-theme', this.currentTheme);
        
        const themeToggle = document.getElementById('theme-toggle');
        const icon = themeToggle?.querySelector('i');
        if (icon) {
            icon.className = this.currentTheme === 'dark' ? 'bi bi-moon-fill' : 'bi bi-sun-fill';
        }
        
        // Update particle system theme
        if (this.particleSystem && this.particleSystem.setTheme) {
            this.particleSystem.setTheme(this.currentTheme === 'dark');
        }
        
        this.saveUserPreferences();
        this.showNotification(`Switched to ${this.currentTheme} theme`, 'info');
    }
    
    
    
    // Notifications
    showNotification(message, type = 'info') {
        const container = document.getElementById('notification-container');
        if (!container) return;
        
        const notification = document.createElement('div');
        notification.className = `notification ${type}`;
        notification.textContent = message;
        
        container.appendChild(notification);
        
        // Auto remove after 5 seconds
        setTimeout(() => {
            if (notification.parentNode) {
                notification.classList.add('fade-out');
                setTimeout(() => {
                    notification.remove();
                }, 300);
            }
        }, 5000);
        
        // Allow manual close
        notification.addEventListener('click', () => {
            notification.classList.add('fade-out');
            setTimeout(() => {
                notification.remove();
            }, 300);
        });
    }
    
    // Data Management
    saveChatHistory() {
        // In a real app, this would save to localStorage or a database
        try {
            localStorage.setItem('zuno-chat-history', JSON.stringify(this.chatHistory));
        } catch (error) {
            console.warn('Could not save chat history:', error);
        }
    }
    
    loadChatHistory() {
        try {
            const saved = localStorage.getItem('zuno-chat-history');
            if (saved) {
                this.chatHistory = JSON.parse(saved);
            }
        } catch (error) {
            console.warn('Could not load chat history:', error);
            this.chatHistory = [];
        }
    }
    
    loadUserPreferences() {
        try {
            const savedTheme = localStorage.getItem('zuno-theme');
            if (savedTheme) {
                this.currentTheme = savedTheme;
                document.body.setAttribute('data-theme', this.currentTheme);
                
                const themeToggle = document.getElementById('theme-toggle');
                const icon = themeToggle?.querySelector('i');
                if (icon) {
                    icon.className = this.currentTheme === 'dark' ? 'bi bi-moon-fill' : 'bi bi-sun-fill';
                }
            }
        } catch (error) {
            console.warn('Could not load user preferences:', error);
        }
        
        // Load chat history
        this.loadChatHistory();
    }
    
    saveUserPreferences() {
        try {
            localStorage.setItem('zuno-theme', this.currentTheme);
        } catch (error) {
            console.warn('Could not save user preferences:', error);
        }
    }
    
    // Keyboard Shortcuts
    handleKeyboardShortcuts(event) {
        // Ctrl/Cmd + J: Toggle voice input
        if ((event.ctrlKey || event.metaKey) && event.key === 'j') {
            event.preventDefault();
            this.handleVoiceButtonClick();
        }
        
        // Ctrl/Cmd + Enter: Send message
        if ((event.ctrlKey || event.metaKey) && event.key === 'Enter') {
            event.preventDefault();
            if (this.currentInterface === 'main') {
                this.handleSendMessage();
            } else if (this.currentInterface === 'chat') {
                this.handleChatSend();
            }
        }
        
        // Escape: Return to main interface or stop voice
        if (event.key === 'Escape') {
            if (this.voiceAssistant && this.voiceAssistant.isListening) {
                this.stopVoiceInput();
            } else if (this.currentInterface !== 'main') {
                this.showMainInterface();
            }
        }
        
        // Space: Toggle voice (when not in input field)
        if (event.code === 'Space' && !event.target.matches('input, textarea')) {
            event.preventDefault();
            this.handleVoiceButtonClick();
        }
    }
    
    // Utility Functions
    formatTime(date) {
        return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    }
    
    delay(ms) {
        return new Promise(resolve => setTimeout(resolve, ms));
    }
    
    // Cleanup
    destroy() {
        if (this.voiceAssistant) {
            this.voiceAssistant.destroy();
        }
        
        if (this.voiceVisualizer) {
            this.voiceVisualizer.stopVisualization();
        }
        
        if (this.particleSystem) {
            this.particleSystem.stop();
        }
        
        // Remove event listeners
        document.removeEventListener('keydown', this.handleKeyboardShortcuts);
        window.removeEventListener('resize', this.handleResize);
    }
}


// Initialize the application
document.addEventListener('DOMContentLoaded', () => {
    window.zunoApp = new ZunoApp();
});


// Handle page visibility changes
document.addEventListener('visibilitychange', () => {
    if (document.hidden && window.zunoApp?.voiceAssistant) {
        // Stop voice input when page becomes hidden
        window.zunoApp.voiceAssistant.stopListening();
    }
});

// Handle page unload
window.addEventListener('beforeunload', () => {
    if (window.zunoApp) {
        window.zunoApp.destroy();
    }
});

// ===== TOAST NOTIFICATION SYSTEM =====
window.showNotification = function (message, type = 'info') {
    const toast = document.getElementById('toast-notification');
    const toastMessage = document.getElementById('toast-message');
    const toastIcon = document.getElementById('toast-icon');
    
    if (!toast || !toastMessage || !toastIcon) return;
    
    toastMessage.textContent = message;
    
    // Set icon based on type
    if (type === 'success') {
        toastIcon.className = 'bi bi-check-circle-fill';
        toastIcon.style.color = '#4ade80';
    } else if (type === 'error') {
        toastIcon.className = 'bi bi-x-circle-fill';
        toastIcon.style.color = '#ef4444';
    } else {
        toastIcon.className = 'bi bi-info-circle-fill';
        toastIcon.style.color = 'var(--primary-blue)';
    }
    
    toast.style.display = 'block';
    
    // Auto hide after 3 seconds
    setTimeout(() => {
        hideToast();
    }, 3000);
}

window.hideToast = function () {
    const toast = document.getElementById('toast-notification');
    if (!toast) return;
    
    toast.style.animation = 'slideOut 0.3s ease-out';
    setTimeout(() => {
        toast.style.display = 'none';
        toast.style.animation = '';
    }, 300);
}

// ===== USER DATA MANAGEMENT =====
window.saveUserData = function () {
    const userData = {
        name: document.getElementById('profile-name')?.value || 'Guest User',
        email: document.getElementById('profile-email')?.value || 'guest@zuno.ai',
        phone: document.getElementById('profile-phone')?.value || '',
        language: document.getElementById('settings-language')?.value || 'en'
    };
    localStorage.setItem('zunoUserData', JSON.stringify(userData));
    updateNavbarProfile();
    showNotification('Profile saved successfully!', 'success');
}

window.loadUserData = function () {
    const saved = localStorage.getItem('zunoUserData');
    if (saved) {
        const userData = JSON.parse(saved);
        const nameInput = document.getElementById('profile-name');
        const emailInput = document.getElementById('profile-email');
        const phoneInput = document.getElementById('profile-phone');
        const langSelect = document.getElementById('settings-language');
        
        if (nameInput) nameInput.value = userData.name || '';
        if (emailInput) emailInput.value = userData.email || '';
        if (phoneInput) phoneInput.value = userData.phone || '';
        if (langSelect) langSelect.value = userData.language || 'en';
        
        updateNavbarProfile();
    }
}

window.updateNavbarProfile = function () {
    const saved = localStorage.getItem('zunoUserData');
    if (saved) {
        const userData = JSON.parse(saved);
        const nameEl = document.getElementById('profile-menu-name');
        const emailEl = document.getElementById('profile-menu-email');
        
        if (nameEl) nameEl.textContent = userData.name || 'Guest User';
        if (emailEl) emailEl.textContent = userData.email || 'guest@zuno.ai';
    }
}

window.updateProfileDisplay = function () {
    const saved = localStorage.getItem('zunoUserData');
    if (saved) {
        const userData = JSON.parse(saved);
        const nameEl = document.getElementById('profile-display-name');
        const emailEl = document.getElementById('profile-display-email');
        const phoneEl = document.getElementById('profile-display-phone');
        
        if (nameEl) nameEl.textContent = userData.name || 'Guest User';
        if (emailEl) emailEl.textContent = userData.email || 'guest@zuno.ai';
        if (phoneEl) phoneEl.textContent = userData.phone || 'Not provided';
    }
}