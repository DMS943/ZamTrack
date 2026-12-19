import React, { useState, useRef, useEffect, useCallback } from 'react';

export interface DropdownItem {
  id: string;
  label: string;
  onClick?: () => void;
  disabled?: boolean;
}

export interface DropdownProps {
  items: DropdownItem[];
  trigger: React.ReactNode;
  onItemClick?: (item: DropdownItem) => void;
  align?: 'left' | 'right';
  className?: string;
  ariaLabel?: string;
}

export const Dropdown = React.forwardRef<HTMLDivElement, DropdownProps>(
  ({ items, trigger, onItemClick, align = 'left', className = '', ariaLabel }, ref) => {
    const [isOpen, setIsOpen] = useState(false);
    const triggerRef = useRef<HTMLButtonElement>(null);
    const menuRef = useRef<HTMLDivElement>(null);
    const [highlightedIndex, setHighlightedIndex] = useState(-1);

    const handleClose = useCallback(() => {
      setIsOpen(false);
      setHighlightedIndex(-1);
    }, []);

    const handleItemClick = (item: DropdownItem) => {
      if (item.disabled) return;
      item.onClick?.();
      onItemClick?.(item);
      handleClose();
    };

    const handleKeyDown = useCallback(
      (e: KeyboardEvent) => {
        if (!isOpen) {
          if (e.key === 'Enter' || e.key === ' ') {
            setIsOpen(true);
            setHighlightedIndex(0);
          }
          return;
        }

        switch (e.key) {
          case 'ArrowDown':
            e.preventDefault();
            setHighlightedIndex((prev) => (prev + 1) % items.length);
            break;
          case 'ArrowUp':
            e.preventDefault();
            setHighlightedIndex((prev) => (prev - 1 + items.length) % items.length);
            break;
          case 'Enter':
            e.preventDefault();
            if (highlightedIndex >= 0 && highlightedIndex < items.length) {
              handleItemClick(items[highlightedIndex]);
            }
            break;
          case 'Escape':
            e.preventDefault();
            handleClose();
            break;
          default:
            break;
        }
      },
      [isOpen, items, highlightedIndex, handleClose, handleItemClick]
    );

    useEffect(() => {
      if (isOpen) {
        triggerRef.current?.addEventListener('keydown', handleKeyDown);
        return () => {
          triggerRef.current?.removeEventListener('keydown', handleKeyDown);
        };
      }
    }, [isOpen, handleKeyDown]);

    useEffect(() => {
      const handleClickOutside = (e: MouseEvent) => {
        if (
          menuRef.current &&
          triggerRef.current &&
          !menuRef.current.contains(e.target as Node) &&
          !triggerRef.current.contains(e.target as Node)
        ) {
          handleClose();
        }
      };

      if (isOpen) {
        document.addEventListener('mousedown', handleClickOutside);
        return () => {
          document.removeEventListener('mousedown', handleClickOutside);
        };
      }
    }, [isOpen, handleClose]);

    const alignClasses = align === 'right' ? 'right-0' : 'left-0';

    return (
      <div ref={ref} className={`relative inline-block ${className}`}>
        <button
          ref={triggerRef}
          onClick={() => setIsOpen(!isOpen)}
          onKeyDown={handleKeyDown}
          className="flex items-center gap-2 px-4 py-2 bg-white border border-gray-300 rounded-md hover:bg-gray-50 transition-colors duration-200 focus:outline-none focus:ring-2 focus:ring-blue-500"
          aria-haspopup="true"
          aria-expanded={isOpen}
          aria-label={ariaLabel}
        >
          {trigger}
        </button>

        {isOpen && (
          <div
            ref={menuRef}
            role="menu"
            className={`absolute top-full mt-2 ${alignClasses} w-48 bg-white border border-gray-300 rounded-md shadow-lg z-50`}
          >
            {items.length === 0 ? (
              <div className="px-4 py-3 text-sm text-gray-500">No items</div>
            ) : (
              <ul className="py-1">
                {items.map((item, index) => (
                  <li key={item.id}>
                    <button
                      role="menuitem"
                      onClick={() => handleItemClick(item)}
                      onMouseEnter={() => setHighlightedIndex(index)}
                      disabled={item.disabled}
                      className={`w-full text-left px-4 py-2 transition-colors duration-150 ${
                        highlightedIndex === index ? 'bg-blue-50 text-blue-700' : 'text-gray-900 hover:bg-gray-100'
                      } ${item.disabled ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer'}`}
                      aria-disabled={item.disabled}
                    >
                      {item.label}
                    </button>
                  </li>
                ))}
              </ul>
            )}
          </div>
        )}
      </div>
    );
  }
);

Dropdown.displayName = 'Dropdown';
