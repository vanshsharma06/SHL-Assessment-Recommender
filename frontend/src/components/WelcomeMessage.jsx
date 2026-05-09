import React from 'react';
import { AlertCircle, CheckCircle, Info } from 'lucide-react';

const WelcomeMessage = () => {
  const examples = [
    "I need to hire a Java developer",
    "Assessments for a senior sales role",
    "Technical tests for a data analyst position",
    "Personality assessments for leadership roles",
  ];

  return (
    <div className="flex flex-col items-center justify-center h-full px-6 py-12">
      <div className="max-w-2xl text-center">
        <div className="mb-6">
          <div className="inline-flex items-center justify-center w-16 h-16 rounded-full bg-gradient-to-br from-primary-500 to-primary-600 mb-4">
            <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
            </svg>
          </div>
          <h2 className="text-2xl font-bold text-gray-900 dark:text-gray-100 mb-2">
            Welcome to SHL Assessment Recommender
          </h2>
          <p className="text-gray-600 dark:text-gray-400">
            I'll help you find the perfect SHL assessments for your hiring needs.
            Just tell me about the role you're hiring for.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-8">
          <div className="flex items-start gap-3 p-4 bg-blue-50 dark:bg-blue-900/20 rounded-lg">
            <CheckCircle className="w-5 h-5 text-blue-600 dark:text-blue-400 flex-shrink-0 mt-0.5" />
            <div className="text-left">
              <h3 className="font-semibold text-gray-900 dark:text-gray-100 mb-1">
                Smart Recommendations
              </h3>
              <p className="text-sm text-gray-600 dark:text-gray-400">
                Get personalized assessment suggestions based on your requirements
              </p>
            </div>
          </div>

          <div className="flex items-start gap-3 p-4 bg-green-50 dark:bg-green-900/20 rounded-lg">
            <Info className="w-5 h-5 text-green-600 dark:text-green-400 flex-shrink-0 mt-0.5" />
            <div className="text-left">
              <h3 className="font-semibold text-gray-900 dark:text-gray-100 mb-1">
                Expert Guidance
              </h3>
              <p className="text-sm text-gray-600 dark:text-gray-400">
                Clarification questions to ensure you get the right assessments
              </p>
            </div>
          </div>
        </div>

        <div className="text-left">
          <p className="text-sm font-medium text-gray-700 dark:text-gray-300 mb-3">
            Try asking about:
          </p>
          <div className="flex flex-wrap gap-2">
            {examples.map((example, index) => (
              <button
                key={index}
                onClick={() => {
                  window.dispatchEvent(new CustomEvent('example-click', { detail: example }));
                }}
                className="px-3 py-1.5 text-sm bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-300 rounded-full hover:bg-gray-200 dark:hover:bg-gray-600 transition-colors"
              >
                {example}
              </button>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};

export default WelcomeMessage;
