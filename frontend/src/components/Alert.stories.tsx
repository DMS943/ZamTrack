import { Meta, StoryObj } from '@storybook/react';
import React, { useState } from 'react';
import { Alert } from './Alert';

const meta: Meta<typeof Alert> = {
  title: 'Components/Alert',
  component: Alert,
  parameters: {
    layout: 'padded',
  },
  tags: ['autodocs'],
  argTypes: {
    variant: {
      control: 'select',
      options: ['info', 'success', 'warning', 'error'],
    },
    dismissible: {
      control: 'boolean',
    },
  },
};

export default meta;
type Story = StoryObj<typeof Alert>;

export const Info: Story = {
  args: {
    variant: 'info',
    title: 'Information',
    children: 'This is an informational alert message.',
  },
};

export const Success: Story = {
  args: {
    variant: 'success',
    title: 'Success',
    children: 'Your action has been completed successfully.',
  },
};

export const Warning: Story = {
  args: {
    variant: 'warning',
    title: 'Warning',
    children: 'Please review this important warning message.',
  },
};

export const Error: Story = {
  args: {
    variant: 'error',
    title: 'Error',
    children: 'An error occurred. Please try again.',
  },
};

export const Dismissible: Story = {
  args: {
    variant: 'info',
    title: 'Dismissible Alert',
    children: 'Click the X button to dismiss this alert.',
    dismissible: true,
  },
};

export const DismissibleInteractive: Story = {
  render: () => {
    const [showAlert, setShowAlert] = useState(true);

    return (
      <div className="space-y-4">
        {showAlert && (
          <Alert variant="success" dismissible onDismiss={() => setShowAlert(false)}>
            This alert can be dismissed by clicking the close button.
          </Alert>
        )}
        {!showAlert && (
          <button
            onClick={() => setShowAlert(true)}
            className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700"
          >
            Show Alert
          </button>
        )}
      </div>
    );
  },
};

export const WithoutTitle: Story = {
  args: {
    variant: 'info',
    children: 'This is an alert without a title.',
  },
};

export const LongContent: Story = {
  args: {
    variant: 'warning',
    title: 'Important Notice',
    dismissible: true,
    children: (
      <p>
        This is a longer alert message that contains more detailed information. It can contain multiple lines and more
        complex content to provide context to the user about what action they need to take.
      </p>
    ),
  },
};

export const AllVariants: Story = {
  render: () => (
    <div className="space-y-4">
      <Alert variant="info" title="Info">
        This is an informational message.
      </Alert>
      <Alert variant="success" title="Success">
        Operation completed successfully.
      </Alert>
      <Alert variant="warning" title="Warning">
        Please pay attention to this warning.
      </Alert>
      <Alert variant="error" title="Error">
        An error has occurred.
      </Alert>
    </div>
  ),
};
