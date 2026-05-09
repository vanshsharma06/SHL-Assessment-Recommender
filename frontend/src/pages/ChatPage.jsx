import React, { useState, useEffect, useRef } from 'react';
import { chatApi } from '../services/api';
import ChatHeader from '../components/ChatHeader';
import ChatMessage from '../components/ChatMessage';
import ChatInput from '../components/ChatInput';
import WelcomeMessage from '../components/WelcomeMessage';

const ChatPage = () => {
  const [messages, setMessages] = useState([]);
  const [conversationId, setConversationId] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [isTyping, setIsTyping] = useState(false);
  const [isClearing, setIsClearing] = useState(false);
  const [error, setError] = useState(null);
  const messagesEndRef = useRef(null);

  // Auto-scroll to bottom when messages change
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isTyping]);

  // Handle example clicks
  useEffect(() => {
    const handleExampleClick = (event) => {
      const example = event.detail;
      if (example) {
        handleSendMessage(example);
      }
    };

    window.addEventListener('example-click', handleExampleClick);
    return () => window.removeEventListener('example-click', handleExampleClick);
  }, []);

  const handleSendMessage = async (userMessage) => {
    if (!userMessage.trim() || isLoading) return;

    setError(null);
    setIsLoading(true);

    // Add user message
    const newUserMessage = {
      role: 'user',
      content: userMessage,
    };

    const updatedMessages = [...messages, newUserMessage];
    setMessages(updatedMessages);

    try {
      // Show typing indicator
      setIsTyping(true);

      // Convert messages to API format (exclude the current user message from history)
      const history = messages.map(msg => ({
        role: msg.role,
        content: msg.content
      }));

      // Call API
      const response = await chatApi.sendMessage({
        message: userMessage,
        history: history,
        conversation_id: conversationId
      });

      console.log('API Response:', response);
      console.log('Recommendations from API:', response.recommendations);
      console.log('Recommendations type:', typeof response.recommendations);
      console.log('Recommendations is array:', Array.isArray(response.recommendations));

      // Update conversation ID from response
      if (response.conversation_id) {
        setConversationId(response.conversation_id);
      }

      // Remove typing indicator
      setIsTyping(false);

      // Add assistant response
      const assistantMessage = {
        role: 'assistant',
        content: response.message,
        recommendations: response.recommendations || [],
      };

      setMessages([...updatedMessages, assistantMessage]);
    } catch (err) {
      setIsTyping(false);
      setError(err.message);
      console.error('Error sending message:', err);

      // Add error message
      const errorMessage = {
        role: 'assistant',
        content: `Sorry, I encountered an error: ${err.message}. Please try again.`,
        isError: true,
      };

      setMessages([...updatedMessages, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleClearChat = () => {
    setIsClearing(true);
    setMessages([]);
    setConversationId(null);
    setError(null);
    setTimeout(() => setIsClearing(false), 500);
  };

  const handleRetry = () => {
    setError(null);
    if (messages.length > 0) {
      const lastUserMessage = [...messages].reverse().find(m => m.role === 'user');
      if (lastUserMessage) {
        handleSendMessage(lastUserMessage.content);
      }
    }
  };

  return (
    <div className="flex flex-col h-screen bg-gray-50 dark:bg-gray-900">
      <ChatHeader onClear={handleClearChat} isClearing={isClearing} />

      {/* Error banner */}
      {error && (
        <div className="mx-4 mt-4 p-4 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg flex items-center gap-3">
          <svg className="w-5 h-5 text-red-600 dark:text-red-400 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
          <div className="flex-1">
            <p className="text-sm font-medium text-red-800 dark:text-red-300">
              {error}
            </p>
          </div>
          <button
            onClick={handleRetry}
            className="px-3 py-1 text-sm font-medium text-red-700 dark:text-red-300 bg-red-100 dark:bg-red-900/30 rounded hover:bg-red-200 dark:hover:bg-red-900/50 transition-colors"
          >
            Retry
          </button>
        </div>
      )}

      {/* Messages area */}
      <div className="flex-1 overflow-y-auto px-4 py-6 scrollbar-thin">
        {messages.length === 0 ? (
          <WelcomeMessage />
        ) : (
          <div className="max-w-4xl mx-auto">
            {messages.map((message, index) => (
              <ChatMessage
                key={index}
                message={message.content}
                isUser={message.role === 'user'}
                recommendations={message.recommendations}
                isError={message.isError}
              />
            ))}
            {isTyping && (
              <ChatMessage
                message=""
                isUser={false}
                isTyping={true}
              />
            )}
            <div ref={messagesEndRef} />
          </div>
        )}
      </div>

      {/* Input area */}
      <div className="border-t border-gray-200 bg-white px-4 py-4 dark:border-gray-700 dark:bg-gray-800">
        <div className="max-w-4xl mx-auto">
          <ChatInput
            onSendMessage={handleSendMessage}
            disabled={isLoading}
          />
          <p className="text-xs text-center text-gray-500 dark:text-gray-400 mt-2">
            Powered by AI • Recommendations are based on SHL catalog data
          </p>
        </div>
      </div>
    </div>
  );
};

export default ChatPage;
