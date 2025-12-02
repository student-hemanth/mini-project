class AIResponses {
    static conversationHistory = [];
    static isProcessing = false;
    static apiUrl = window.ZUNO_CONFIG?.API_URL || 'http://localhost:5000/api';
    
    static patterns = {
        greeting: [
            /^(hi|hello|hey|good morning|good afternoon|good evening)/i,
            /^(what's up|how are you|how's it going)/i
        ],
        
        weather: [
            /weather|temperature|rain|sunny|cloudy|forecast/i
        ],
        
        time: [
            /time|clock|hour|minute|what time/i,
            /date|today|calendar|day|month|year/i
        ],
        
        joke: [
            /joke|funny|laugh|humor|comic/i,
            /tell me something funny/i
        ],
        
        help: [
            /help|assist|support|what can you do/i,
            /how do you work|capabilities|features/i
        ],
        
        math: [
            /calculate|math|add|subtract|multiply|divide|plus|minus/i,
            /\d+\s*[\+\-\*\/]\s*\d+/
        ],
        
        compliment: [
            /you're (great|awesome|amazing|cool|smart|helpful)/i,
            /good job|well done|thank you|thanks/i
        ],
        
        technology: [
            /technology|tech|ai|artificial intelligence|programming|coding/i,
            /computer|software|hardware|internet|web/i
        ],
        
        personal: [
            /who are you|what are you|your name/i,
            /created|made|built|developed/i
        ]
    };

    static fallbackResponses = {
        greeting: [
            "Hello! I'm NOVA, your AI assistant. How can I help you today?",
            "Hi there! Great to see you. What would you like to know or do?",
            "Hey! I'm here and ready to assist. What's on your mind?",
            "Good to see you! I'm NOVA, and I'm here to help with whatever you need.",
            "Hello! Welcome back. How can I make your day better?"
        ],
        
        weather: [
            "I'd love to help with weather information! However, I don't have access to real-time weather data right now. I recommend checking your local weather app or website for the most accurate forecast.",
            "For current weather conditions, I'd suggest checking a reliable weather service like Weather.com or your phone's weather app, as I don't have access to live weather data at the moment.",
            "Weather updates require real-time data that I can't access right now. Try asking your voice assistant or checking a weather website for current conditions in your area!"
        ],
        
        time: [
            `The current time is ${new Date().toLocaleTimeString()}.`,
            `Right now it's ${new Date().toLocaleTimeString()}. The date is ${new Date().toLocaleDateString()}.`,
            `It's currently ${new Date().toLocaleTimeString()} on ${new Date().toLocaleDateString()}.`
        ],
        
        joke: [
            "Why don't scientists trust atoms? Because they make up everything!",
            "I told my wife she was drawing her eyebrows too high. She looked surprised!",
            "Why don't programmers like nature? It has too many bugs!",
            "What do you call a bear with no teeth? A gummy bear!",
            "Why did the math book look so sad? Because it had too many problems!",
            "What's the best thing about Switzerland? I don't know, but the flag is a big plus!"
        ],
        
        help: [
            "I can help you with many things! I can answer questions, have conversations, tell jokes, help with basic math, provide information on various topics, and much more. Just ask me anything you'd like to know!",
            "Here's what I can do:\n• Answer questions on various topics\n• Have conversations and chat\n• Tell jokes and fun facts\n• Help with basic calculations\n• Provide explanations and definitions\n• Assist with creative tasks\n\nWhat would you like to try?",
            "I'm designed to be helpful, informative, and engaging! I can discuss topics ranging from science and technology to entertainment and everyday questions. I can also help with problem-solving, creative thinking, and learning new things. What interests you most?"
        ],
        
        compliment: [
            "Thank you so much! That really means a lot. I'm here whenever you need help!",
            "You're too kind! I really enjoy helping and chatting with you.",
            "Aww, thank you! I'm glad I could be helpful. Is there anything else you'd like to know?",
            "That's so nice of you to say! I'm always happy to assist. What else can I help you with?"
        ],
        
        technology: [
            "Technology is fascinating! I'm an AI assistant powered by artificial intelligence and natural language processing. I love discussing everything from programming and software development to the latest tech trends. What aspect of technology interests you most?",
            "AI and technology are evolving so rapidly! As an AI myself, I find it amazing how we can have natural conversations like this. Whether it's machine learning, web development, or emerging tech trends, I'm happy to chat about it all!",
            "The world of technology is constantly changing! From AI and machine learning to web development, mobile apps, and emerging technologies like VR and blockchain - there's always something new to explore. What would you like to discuss?"
        ],
        
        personal: [
            "I'm NOVA, an AI assistant designed to be helpful, informative, and engaging! I was created to assist with various tasks, answer questions, and have meaningful conversations. Think of me as your digital companion ready to help with whatever you need!",
            "Hi! I'm NOVA, your AI assistant. I'm here to help answer questions, provide information, and chat about a wide range of topics. I was created to make your life easier and more enjoyable!",
            "I'm an AI assistant named NOVA. My purpose is to assist you with information, answer your questions, and engage in interesting conversations. I was developed using advanced AI technologies to understand and respond to your needs!"
        ]
    };

    static async getResponse(userMessage) {
        if (this.isProcessing) {
            return "Please wait, I'm still processing your previous message...";
        }

        try {
            this.isProcessing = true;
            
            // Add user message to conversation history
            this.conversationHistory.push({
                role: "user",
                content: userMessage
            });

            // Try to get AI response first
            const aiResponse = await this.getAIResponse(userMessage);
            
            if (aiResponse) {
                // Add AI response to conversation history
                this.conversationHistory.push({
                    role: "assistant",
                    content: aiResponse
                });
                
                return aiResponse;
            } else {
                // Fallback to pattern-based responses
                return this.getPatternResponse(userMessage);
            }
            
        } catch (error) {
            console.error('Error getting AI response:', error);
            return this.getPatternResponse(userMessage);
        } finally {
            this.isProcessing = false;
        }
    }

    static async getAIResponse(userMessage) {
        try {
            // Call backend API
            const response = await fetch(`${this.apiUrl}/chat`, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({
                    message: userMessage
                })
            });

            if (!response.ok) {
                console.warn(`Backend API request failed: ${response.status}`);
                return null;
            }

            const data = await response.json();
            
            if (data.success && data.response) {
                // Show notifications for special actions
                if (data.action === 'email_sent') {
                    this.showNotification('Email sent successfully!', 'success');
                } else if (data.action === 'task_prioritized') {
                    this.showNotification('Task prioritized!', 'success');
                }
                
                return data.response;
            }
            
            return null;
            
        } catch (error) {
            console.error('Backend API Error:', error);
            return null;
        }
    }
    
    static showNotification(message, type) {
        // Try to use app-level notification if available
        if (window.zunoApp && window.zunoApp.showNotification) {
            window.zunoApp.showNotification(message, type);
        } else {
            console.log(`[${type.toUpperCase()}] ${message}`);
        }
    }

    static getPatternResponse(message) {
        const lowerMessage = message.toLowerCase();
        
        // Check for specific patterns
        for (const [category, patterns] of Object.entries(this.patterns)) {
            for (const pattern of patterns) {
                if (pattern.test(lowerMessage)) {
                    const responses = this.fallbackResponses[category];
                    if (responses) {
                        return responses[Math.floor(Math.random() * responses.length)];
                    }
                }
            }
        }

        // Handle math expressions
        const mathMatch = lowerMessage.match(/(\d+)\s*([\+\-\*\/])\s*(\d+)/);
        if (mathMatch) {
            const [, num1, operator, num2] = mathMatch;
            const n1 = parseFloat(num1);
            const n2 = parseFloat(num2);
            let result;
            
            switch (operator) {
                case '+':
                    result = n1 + n2;
                    break;
                case '-':
                    result = n1 - n2;
                    break;
                case '*':
                    result = n1 * n2;
                    break;
                case '/':
                    result = n2 !== 0 ? n1 / n2 : 'Cannot divide by zero';
                    break;
                default:
                    result = 'Invalid operation';
            }
            
            return `${n1} ${operator} ${n2} = ${result}`;
        }

        // Default response for unrecognized patterns
        return this.getDefaultResponse(message);
    }

    static getDefaultResponse(message) {
        const defaultResponses = [
            "That's an interesting question! I'd be happy to help you with that. Could you provide a bit more context?",
            "I understand you're asking about that topic. While I don't have specific information readily available, I can try to help if you give me more details.",
            "That's a great question! I'm always learning and improving. Is there a particular aspect of this you'd like me to focus on?",
            "I appreciate you asking! While I might not have all the details on that specific topic, I'm here to help however I can.",
            "Interesting! I'd love to help you explore that further. Could you tell me more about what you're looking for?",
            "That's something I'd like to help you with! Can you provide a bit more information so I can give you a better response?"
        ];
        
        return defaultResponses[Math.floor(Math.random() * defaultResponses.length)];
    }

    static clearConversationHistory() {
        this.conversationHistory = [];
    }

    static getConversationHistory() {
        return [...this.conversationHistory];
    }
}