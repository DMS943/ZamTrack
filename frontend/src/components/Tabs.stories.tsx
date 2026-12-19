import { Meta, StoryObj } from '@storybook/react';
import React, { useState } from 'react';
import { Tabs, TabItem } from './Tabs';

const meta: Meta<typeof Tabs> = {
  title: 'Components/Tabs',
  component: Tabs,
  parameters: {
    layout: 'centered',
  },
  tags: ['autodocs'],
};

export default meta;
type Story = StoryObj<typeof Tabs>;

const defaultTabs: TabItem[] = [
  {
    id: 'tab1',
    label: 'Tab 1',
    content: <p>This is the content for Tab 1.</p>,
  },
  {
    id: 'tab2',
    label: 'Tab 2',
    content: <p>This is the content for Tab 2.</p>,
  },
  {
    id: 'tab3',
    label: 'Tab 3',
    content: <p>This is the content for Tab 3.</p>,
  },
];

export const Default: Story = {
  args: {
    tabs: defaultTabs,
  },
};

export const WithDisabledTab: Story = {
  args: {
    tabs: [
      {
        id: 'tab1',
        label: 'Active',
        content: <p>Active tab content</p>,
      },
      {
        id: 'tab2',
        label: 'Disabled',
        content: <p>This tab is disabled</p>,
        disabled: true,
      },
      {
        id: 'tab3',
        label: 'Available',
        content: <p>Available tab content</p>,
      },
    ],
  },
};

export const CustomDefault: Story = {
  args: {
    tabs: defaultTabs,
    defaultTabId: 'tab2',
  },
};

export const Interactive: Story = {
  render: () => {
    const [activeTab, setActiveTab] = useState('overview');

    const tabs: TabItem[] = [
      {
        id: 'overview',
        label: 'Overview',
        content: (
          <div className="space-y-3">
            <h3 className="font-semibold">Overview</h3>
            <p className="text-gray-600">This is the overview tab showing general information.</p>
          </div>
        ),
      },
      {
        id: 'details',
        label: 'Details',
        content: (
          <div className="space-y-3">
            <h3 className="font-semibold">Details</h3>
            <ul className="text-gray-600 list-disc list-inside space-y-1">
              <li>Detail 1</li>
              <li>Detail 2</li>
              <li>Detail 3</li>
            </ul>
          </div>
        ),
      },
      {
        id: 'settings',
        label: 'Settings',
        content: (
          <div className="space-y-3">
            <h3 className="font-semibold">Settings</h3>
            <p className="text-gray-600">Configure your preferences here.</p>
          </div>
        ),
      },
    ];

    return (
      <div className="w-full max-w-md">
        <Tabs tabs={tabs} onChange={setActiveTab} ariaLabel="Content sections" />
        <p className="mt-4 text-sm text-gray-600">Active tab: {activeTab}</p>
      </div>
    );
  },
};

export const LongContent: Story = {
  args: {
    tabs: [
      {
        id: 'documentation',
        label: 'Documentation',
        content: (
          <div className="space-y-3">
            <h3 className="font-semibold">Documentation</h3>
            <p>
              Lorem ipsum dolor sit amet, consectetur adipiscing elit. Sed do eiusmod tempor incididunt ut labore et dolore
              magna aliqua. Ut enim ad minim veniam, quis nostrud exercitation ullamco laboris nisi ut aliquip ex ea commodo
              consequat.
            </p>
          </div>
        ),
      },
      {
        id: 'examples',
        label: 'Examples',
        content: (
          <div className="space-y-3">
            <h3 className="font-semibold">Examples</h3>
            <p>Duis aute irure dolor in reprehenderit in voluptate velit esse cillum dolore eu fugiat nulla pariatur.</p>
          </div>
        ),
      },
    ],
  },
};
