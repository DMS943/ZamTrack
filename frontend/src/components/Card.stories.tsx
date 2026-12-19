import { Meta, StoryObj } from '@storybook/react';
import { Card, CardHeader, CardBody, CardFooter } from './Card';
import { Button } from './Button';

const meta: Meta<typeof Card> = {
  title: 'Components/Card',
  component: Card,
  parameters: {
    layout: 'centered',
  },
  tags: ['autodocs'],
  argTypes: {
    withBorder: {
      control: 'boolean',
    },
    withShadow: {
      control: 'boolean',
    },
  },
};

export default meta;
type Story = StoryObj<typeof Card>;

export const Default: Story = {
  args: {
    children: <CardBody>Simple card content</CardBody>,
  },
};

export const WithHeader: Story = {
  render: () => (
    <Card className="w-96">
      <CardHeader>
        <h2 className="text-lg font-semibold">Card Title</h2>
      </CardHeader>
      <CardBody>This is the main content of the card.</CardBody>
    </Card>
  ),
};

export const WithHeaderBodyFooter: Story = {
  render: () => (
    <Card className="w-96">
      <CardHeader>
        <h2 className="text-lg font-semibold">User Profile</h2>
      </CardHeader>
      <CardBody>
        <p className="text-gray-700">
          This card demonstrates the full layout with header, body, and footer sections.
        </p>
      </CardBody>
      <CardFooter className="flex gap-2 justify-end">
        <Button variant="secondary" size="sm">
          Cancel
        </Button>
        <Button variant="primary" size="sm">
          Save
        </Button>
      </CardFooter>
    </Card>
  ),
};

export const NoBorder: Story = {
  args: {
    withBorder: false,
    children: <CardBody>Card without border</CardBody>,
  },
};

export const NoShadow: Story = {
  args: {
    withShadow: false,
    children: <CardBody>Card without shadow</CardBody>,
  },
};

export const ComplexLayout: Story = {
  render: () => (
    <Card className="w-full max-w-md">
      <CardHeader>
        <h3 className="text-xl font-bold text-gray-900">Account Settings</h3>
        <p className="text-sm text-gray-500 mt-1">Manage your profile information</p>
      </CardHeader>
      <CardBody className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Full Name</label>
          <input type="text" className="w-full px-3 py-2 border border-gray-300 rounded-md" defaultValue="John Doe" />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Email</label>
          <input type="email" className="w-full px-3 py-2 border border-gray-300 rounded-md" defaultValue="john@example.com" />
        </div>
      </CardBody>
      <CardFooter className="flex gap-2 justify-end">
        <Button variant="secondary" size="sm">
          Reset
        </Button>
        <Button variant="primary" size="sm">
          Update
        </Button>
      </CardFooter>
    </Card>
  ),
};
