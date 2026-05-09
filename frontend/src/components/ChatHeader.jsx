import React from 'react';
import { RefreshCw, Trash2, Sparkles } from 'lucide-react';

const ChatHeader = ({ onClear, isClearing }) => {
  return (
    <header className="border-b border-gray-200 bg-white px-6 py-4 dark:border-gray-700 dark:bg-gray-800">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="flex items-center justify-center w-10 h-10 rounded-lg bg-gradient-to-br from-primary-500 to-primary-600">
            <Sparkles className="w-6 h-6 text-white" />
          </div>
          <div>
            <h1 className="text-xl font-bold text-gray-900 dark:text-gray-100">
              SHL Assessment Recommender
            </h1>
            <p className="text-sm text-gray-500 dark:text-gray-400">
              Find the perfect assessments for your hiring needs
            </p>
          </div>
        </div>

        <button
          onClick={onClear}
          disabled={isClearing}
          className="flex items-center gap-2 px-3 py-2 text-sm font-medium text-gray-600 rounded-lg hover:bg-gray-100 focus:outline-none focus:ring-2 focus:ring-primary-500/20 disabled:opacity-50 disabled:cursor-not-allowed dark:text-gray-400 dark:hover:bg-gray-700 transition-colors"
        >
          {isClearing ? (
            <RefreshCw className="w-4 h-4 animate-spin" />
          ) : (
            <Trash2 className="w-4 h-4" />
          )}
          Clear Chat
        </button>
      </div>
    </header>
  );
};

export default ChatHeader;
