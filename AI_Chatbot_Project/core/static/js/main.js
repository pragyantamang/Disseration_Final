// core/static/js/main.js

function toggleMenu() {
    const navLinks = document.querySelector('.nav-links');
    navLinks.classList.toggle('active');
}

// Global variable to store selected symptoms
let selectedSymptoms = [];

// Function to handle symptom selection from buttons (sends immediately)
function selectSymptom(symptomText) {
    const chatbotInput = document.getElementById('chatbot-input');
    const chatbotSend = document.getElementById('chatbot-send');
    
    if (chatbotInput && chatbotSend) {
        chatbotInput.value = symptomText;
        chatbotSend.click();
    }
}

// Function to fill message box without sending (new function)
function fillMessageBox(symptomText) {
    const chatbotInput = document.getElementById('chatbot-input');
    
    if (chatbotInput) {
        chatbotInput.value = symptomText;
        chatbotInput.focus(); // Focus the input so user can see it's filled
    }
}

// Function to toggle symptom selection
function toggleSymptomSelection(element, symptomText) {
    // Toggle selected class
    element.classList.toggle('selected');
    
    // Update selectedSymptoms array
    if (element.classList.contains('selected')) {
        if (!selectedSymptoms.includes(symptomText)) {
            selectedSymptoms.push(symptomText);
        }
    } else {
        selectedSymptoms = selectedSymptoms.filter(symptom => symptom !== symptomText);
    }
    
    // Update selected symptoms display
    updateSelectedSymptomsDisplay();
}

// Function to update the selected symptoms display
function updateSelectedSymptomsDisplay() {
    const selectedSymptomsContainer = document.getElementById('selected-symptoms');
    if (!selectedSymptomsContainer) return;
    
    if (selectedSymptoms.length > 0) {
        selectedSymptomsContainer.innerHTML = '<strong>Selected:</strong> ' + selectedSymptoms.join(', ');
        selectedSymptomsContainer.style.display = 'block';
        document.getElementById('submit-symptoms-btn').style.display = 'inline-block';
    } else {
        selectedSymptomsContainer.style.display = 'none';
        document.getElementById('submit-symptoms-btn').style.display = 'none';
    }
}

// Function to submit multiple selected symptoms
function submitSelectedSymptoms() {
    if (selectedSymptoms.length === 0) return;
    
    const chatbotInput = document.getElementById('chatbot-input');
    const chatbotSend = document.getElementById('chatbot-send');
    
    if (chatbotInput && chatbotSend) {
        chatbotInput.value = "I have the following symptoms: " + selectedSymptoms.join(', ');
        chatbotSend.click();
        
        // Clear selections after submission
        selectedSymptoms = [];
        const symptomButtons = document.querySelectorAll('.symptom-option.selected');
        symptomButtons.forEach(button => button.classList.remove('selected'));
        updateSelectedSymptomsDisplay();
        
        // Hide the symptom selection area
        document.getElementById('symptom-selection-area').style.display = 'none';
    }
}

// Function to submit direct symptom input
function submitDirectInput() {
    const directInput = document.getElementById('direct-symptom-input');
    if (!directInput || !directInput.value.trim()) return;
    
    const chatbotInput = document.getElementById('chatbot-input');
    const chatbotSend = document.getElementById('chatbot-send');
    
    if (chatbotInput && chatbotSend) {
        chatbotInput.value = directInput.value.trim();
        chatbotSend.click();
        
        // Clear the input after submission
        directInput.value = '';
        
        // Hide the symptom selection area
        document.getElementById('symptom-selection-area').style.display = 'none';
    }
}

// Optional: Close menu when clicking outside
document.addEventListener("click", function(e) {
    const nav = document.querySelector(".nav-links");
    const toggle = document.querySelector(".menu-toggle");
    if (!nav.contains(e.target) && !toggle.contains(e.target)) {
        nav.classList.remove("active");
    }
});

// === Chatbot Logic ===
// Symptoms are now displayed directly in the interface, no need for showSymptomSelector

// Global variable to store conversation state
let conversationState = {};

document.addEventListener('DOMContentLoaded', function() {
    const chatbotBtn = document.getElementById('chatbot-btn');
    const chatbotModal = document.getElementById('chatbot-modal');
    const chatbotClose = document.getElementById('chatbot-close');
    const chatbotSend = document.getElementById('chatbot-send');
    const chatbotInput = document.getElementById('chatbot-input');
    const chatbotMessages = document.getElementById('chatbot-messages');

    function appendMessage(sender, text, isHTML = false) {
        const msgDiv = document.createElement('div');
        msgDiv.className = sender === 'user' ? 'chatbot-msg-user' : 'chatbot-msg-bot';
        
        if (isHTML) {
            msgDiv.innerHTML = text;
        } else {
        msgDiv.textContent = text;
        }
        
        chatbotMessages.appendChild(msgDiv);
        chatbotMessages.scrollTop = chatbotMessages.scrollHeight;
    }

    async function botReply(userMsg) {
        // Show typing indicator
        showTypingIndicator();
        
        try {
            // Call the medical NLP API with conversation state
            const response = await fetch('/medical-nlp/api/analyze', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': getCsrfToken()
                },
                body: JSON.stringify({
                    text: userMsg,
                    user_id: getUserId(),
                    conversation_state: conversationState
                })
            });
            
            const data = await response.json();
            removeTypingIndicator();
            
            if (data.error) {
                return "Sorry, I encountered an error processing your request. Please try again.";
            }
            
            // Update conversation state if provided
            if (data.conversation_state) {
                conversationState = data.conversation_state;
            } else {
                // Reset conversation state if not in a multi-step flow
                conversationState = {};
            }
            
            // If it's a symptom request, add some example buttons
            if (data.is_symptom_request) {
                // Create a message with clickable symptom examples
                const symptomExamples = [
                    { text: "I have a headache and fever", label: "Headache & fever" },
                    { text: "My chest hurts when I breathe", label: "Chest pain when breathing" },
                    { text: "I feel dizzy and nauseous", label: "Dizziness & nausea" },
                    { text: "I have pain in my abdomen", label: "Abdominal pain" },
                    { text: "My joints are swollen and painful", label: "Joint pain & swelling" }
                ];
                
                let examplesHtml = `
                    ${data.message}
                    <div class="symptom-options">
                `;
                
                symptomExamples.forEach(example => {
                    examplesHtml += `<button class="symptom-option" onclick="selectSymptom('${example.text}')">${example.label}</button>`;
                });
                
                examplesHtml += `</div>`;
                
                return examplesHtml;
            }
            
            // If awaiting symptom confirmation, add quick response buttons
            if (data.awaiting_confirmation) {
                let confirmationHtml = `
                    ${data.message}
                    <div class="confirmation-options">
                        <button class="confirmation-option" onclick="selectSymptom('Yes, for about 3 days')">Yes, for about 3 days</button>
                        <button class="confirmation-option" onclick="selectSymptom('Yes, since last week')">Yes, since last week</button>
                        <button class="confirmation-option" onclick="selectSymptom('Yes, for over a month')">Yes, for over a month</button>
                        <button class="confirmation-option negative" onclick="selectSymptom('No, those are not my symptoms')">No, those are not my symptoms</button>
                    </div>
                `;
                return confirmationHtml;
            }
            
            // Return the formatted message from the API
            return data.message;
            
        } catch (error) {
            console.error('Error calling medical NLP API:', error);
            removeTypingIndicator();
            return "I'm having trouble connecting to my knowledge base right now. Please try again later.";
        }
    }
    
    // Helper function to get CSRF token
    function getCsrfToken() {
        return document.querySelector('[name=csrfmiddlewaretoken]')?.value || '';
    }
    
    // Helper function to get user ID if logged in
    function getUserId() {
        return document.getElementById('user-id')?.value || null;
    }
    
    // Show typing indicator
    function showTypingIndicator() {
        const indicatorDiv = document.createElement('div');
        indicatorDiv.className = 'chatbot-msg-bot typing-indicator';
        indicatorDiv.id = 'typing-indicator';
        indicatorDiv.innerHTML = '<span></span><span></span><span></span>';
        chatbotMessages.appendChild(indicatorDiv);
        chatbotMessages.scrollTop = chatbotMessages.scrollHeight;
    }
    
    // Remove typing indicator
    function removeTypingIndicator() {
        const indicator = document.getElementById('typing-indicator');
        if (indicator) {
            indicator.remove();
        }
    }

    async function sendMessage() {
        const userMsg = chatbotInput.value.trim();
        if (!userMsg) return;
        
        // Display user message
        appendMessage('user', userMsg);
        chatbotInput.value = '';
        
        // Get bot reply (async)
        const reply = await botReply(userMsg);
        
        // Display bot reply with HTML support
        appendMessage('bot', reply, true);
    }

    chatbotBtn.addEventListener('click', function() {
        chatbotModal.classList.add('active');
        chatbotBtn.style.display = 'none';
        chatbotInput.focus();
        if (chatbotMessages.childElementCount === 0) {
            appendMessage('bot', 'Hi! I am your HealthCare Assistant. How can I help you?');
        }
    });
    chatbotClose.addEventListener('click', function() {
        chatbotModal.classList.remove('active');
        chatbotBtn.style.display = 'flex';
    });
    chatbotSend.addEventListener('click', sendMessage);
    chatbotInput.addEventListener('keydown', function(e) {
        if (e.key === 'Enter') sendMessage();
    });
});

