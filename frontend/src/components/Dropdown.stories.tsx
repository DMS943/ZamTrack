import { Meta, StoryObj } from '@storybook/react';
import React, { useState } from 'react';
import { Dropdown, DropdownItem } from './Dropdown';

const meta: Meta<typeof Dropdown> = {
  title: 'Components/Dropdown',
  component: Dropdown,
  parameters: {
    layout: 'centered',
  },
  tags: ['autodocs'],
};

export default meta;
type Story = StoryObj<typeof Dropdown>;

const defaultItems: DropdownItem[] = [
  { id: '1', label: 'Edit' },
  { id: '2', label: 'Duplicate' },
  { id: '3', label: 'Delete' },
];

const disabledItems: DropdownItem[] = [
  { id: '1', label: 'Edit' },
  { id: '2', label: 'Duplicate', disabled: true },
  { id: '3', label: 'Delete', disabled: true },
];

export const Default: Story = {
  args: {
    items: defaultItems,
    trigger: (
      <span className="flex items-center gap-1">
        Actions
        <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 14l-7 7m0 0l-7-7m7 7V3" />
        </svg>
      </span>
    ),
  },
};

export const WithDisabledItems: Story = {
  args: {
    items: disabledItems,
    trigger: 'Actions',
  },
};

export const AlignRight: Story = {
  args: {
    items: defaultItems,
    trigger: 'Menu',
    align: 'right',
  },
};

export const Interactive: Story = {
  render: () => {
    const [lastAction, setLastAction] = useState<string>('');

    const items: DropdownItem[] = [
      { id: '1', label: 'Create New', onClick: () => setLastAction('Create New') },
      { id: '2', label: 'Edit', onClick: () => setLastAction('Edit') },
      { id: '3', label: 'Delete', onClick: () => setLastAction('Delete') },
    ];

    return (
      <div className="flex flex-col gap-4">
        <Dropdown items={items} trigger="Open Menu" ariaLabel="File operations" />
        {lastAction && <p className="text-sm text-gray-600">Last action: {lastAction}</p>}
      </div>
    );
  },
};

export const LongMenuList: Story = {
  args: {
    items: Array.from({ length: 10 }, (_, i) => ({
      id: `${i + 1}`,
      label: `Option ${i + 1}`,
    })),
    trigger: 'Select Option',
  },
};
