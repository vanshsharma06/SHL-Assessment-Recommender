import React from 'react';
import { Bot, User, ExternalLink, Sparkles } from 'lucide-react';

const cleanMessage = (text) => {
  if (!text) return '';

  // Remove json code blocks
  return text.replace(/```json[\s\S]*?```/g, '').trim();
};

const ChatMessage = ({
  message,
  isUser,
  recommendations,
  isTyping,
  isError,
}) => {
  return (
    <div
      className={`flex ${
        isUser ? 'justify-end' : 'justify-start'
      } mb-6`}
    >
      <div
        className={`flex items-start gap-3 max-w-[85%] ${
          isUser ? 'flex-row-reverse' : ''
        }`}
      >
        {/* Avatar */}
        <div
          className={`flex-shrink-0 w-10 h-10 rounded-full flex items-center justify-center shadow-md ${
            isUser
              ? 'bg-gradient-to-r from-blue-600 to-indigo-600'
              : 'bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700'
          }`}
        >
          {isUser ? (
            <User className="w-5 h-5 text-white" />
          ) : (
            <Bot className="w-5 h-5 text-blue-600 dark:text-blue-400" />
          )}
        </div>

        {/* Message + Recommendations */}
        <div className="flex flex-col gap-3">
          {/* Chat Bubble */}
          <div
            className={`chat-bubble ${
              isUser
                ? 'chat-bubble-user'
                : 'chat-bubble-assistant'
            } ${
              isError
                ? 'bg-red-50 dark:bg-red-900/20 text-red-700 dark:text-red-300'
                : ''
            }`}
          >
            {isTyping ? (
              <div className="typing-indicator flex items-center gap-1">
                <span></span>
                <span></span>
                <span></span>
              </div>
            ) : (
              <div className="whitespace-pre-wrap leading-relaxed">
                {cleanMessage(message)}
              </div>
            )}
          </div>

          {/* Recommendation Cards */}
          {recommendations &&
            Array.isArray(recommendations) &&
            recommendations.length > 0 && (
              <div className="space-y-3 mt-1">
                {recommendations.map((rec, index) => (
                  <a
                    key={index}
                    href={rec.url || '#'}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="recommendation-card block group"
                  >
                    <div className="flex items-start justify-between gap-4">
                      {/* Left Content */}
                      <div className="flex-1">
                        {/* Title */}
                        <div className="flex items-center gap-2 mb-2">
                          <Sparkles className="w-5 h-5 text-yellow-700" />

                          <h4 className="font-semibold text-white text-lg leading-snug">
                            {rec.name || 'Unknown Assessment'}
                          </h4>
                        </div>

                        {/* Test Type */}
                        <p className="text-sm text-blue-400 font-medium mb-2">
                          {rec.test_type || 'Assessment'}
                        </p>

                        {/* Description */}
                        {rec.description && (
                          <p className="text-sm text-blue-900 leading-relaxed">
                            {rec.description}
                          </p>
                        )}
                      </div>

                      {/* External Icon */}
                      <div className="flex-shrink-0 pt-1">
                        <ExternalLink
                          className="
                            w-5
                            h-5
                            text-white/80
                            group-hover:text-white
                            transition-colors
                            duration-200
                          "
                        />
                      </div>
                    </div>
                  </a>
                ))}
              </div>
            )}
        </div>
      </div>
    </div>
  );
};

export default ChatMessage;