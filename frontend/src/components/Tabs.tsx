import React, { useState, useCallback } from 'react';

export interface TabItem {
  id: string;
  label: string;
  content: React.ReactNode;
  disabled?: boolean;
}

export interface TabsProps {
  tabs: TabItem[];
  defaultTabId?: string;
  onChange?: (tabId: string) => void;
  className?: string;
  ariaLabel?: string;
}

export const Tabs = React.forwardRef<HTMLDivElement, TabsProps>(
  ({ tabs, defaultTabId, onChange, className = '', ariaLabel }, ref) => {
    const [activeTabId, setActiveTabId] = useState(defaultTabId || tabs[0]?.id || '');
    const [highlightedIndex, setHighlightedIndex] = useState(0);

    const handleTabClick = useCallback(
      (tabId: string, index: number) => {
        const tab = tabs.find((t) => t.id === tabId);
        if (tab && !tab.disabled) {
          setActiveTabId(tabId);
          setHighlightedIndex(index);
          onChange?.(tabId);
        }
      },
      [tabs, onChange]
    );

    const handleKeyDown = useCallback(
      (e: React.KeyboardEvent, index: number) => {
        const enabledTabsIndices = tabs
          .map((tab, i) => (!tab.disabled ? i : -1))
          .filter((i) => i !== -1);

        let newIndex = highlightedIndex;

        switch (e.key) {
          case 'ArrowLeft':
          case 'ArrowUp':
            e.preventDefault();
            const currentEnabledIndex = enabledTabsIndices.indexOf(highlightedIndex);
            if (currentEnabledIndex > 0) {
              newIndex = enabledTabsIndices[currentEnabledIndex - 1];
            } else {
              newIndex = enabledTabsIndices[enabledTabsIndices.length - 1];
            }
            setHighlightedIndex(newIndex);
            handleTabClick(tabs[newIndex].id, newIndex);
            break;
          case 'ArrowRight':
          case 'ArrowDown':
            e.preventDefault();
            const currentRightIndex = enabledTabsIndices.indexOf(highlightedIndex);
            if (currentRightIndex < enabledTabsIndices.length - 1) {
              newIndex = enabledTabsIndices[currentRightIndex + 1];
            } else {
              newIndex = enabledTabsIndices[0];
            }
            setHighlightedIndex(newIndex);
            handleTabClick(tabs[newIndex].id, newIndex);
            break;
          case 'Home':
            e.preventDefault();
            newIndex = enabledTabsIndices[0];
            setHighlightedIndex(newIndex);
            handleTabClick(tabs[newIndex].id, newIndex);
            break;
          case 'End':
            e.preventDefault();
            newIndex = enabledTabsIndices[enabledTabsIndices.length - 1];
            setHighlightedIndex(newIndex);
            handleTabClick(tabs[newIndex].id, newIndex);
            break;
          default:
            break;
        }
      },
      [tabs, highlightedIndex, handleTabClick]
    );

    const activeTab = tabs.find((t) => t.id === activeTabId);

    return (
      <div ref={ref} className={`w-full ${className}`}>
        <div
          role="tablist"
          aria-label={ariaLabel}
          className="flex border-b border-gray-200 bg-gray-50"
        >
          {tabs.map((tab, index) => (
            <button
              key={tab.id}
              role="tab"
              aria-selected={activeTabId === tab.id}
              aria-controls={`panel-${tab.id}`}
              id={`tab-${tab.id}`}
              disabled={tab.disabled}
              onClick={() => handleTabClick(tab.id, index)}
              onKeyDown={(e) => handleKeyDown(e, index)}
              className={`px-4 py-3 font-medium text-sm transition-colors duration-200 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 ${
                activeTabId === tab.id
                  ? 'text-blue-600 border-b-2 border-blue-600'
                  : 'text-gray-700 hover:text-gray-900'
              } ${tab.disabled ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer'}`}
            >
              {tab.label}
            </button>
          ))}
        </div>
        {activeTab && (
          <div
            role="tabpanel"
            id={`panel-${activeTab.id}`}
            aria-labelledby={`tab-${activeTab.id}`}
            className="p-4"
          >
            {activeTab.content}
          </div>
        )}
      </div>
    );
  }
);

Tabs.displayName = 'Tabs';
