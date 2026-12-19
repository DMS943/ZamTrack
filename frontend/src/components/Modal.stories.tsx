import { Meta, StoryObj } from '@storybook/react';
import React, { useState } from 'react';
import { Modal, ModalHeader, ModalBody, ModalFooter, ModalCloseButton } from './Modal';
import { Button } from './Button';

const meta: Meta<typeof Modal> = {
  title: 'Components/Modal',
  component: Modal,
  tags: ['autodocs'],
};

export default meta;
type Story = StoryObj<typeof Modal>;

export const Default: Story = {
  render: () => {
    const [isOpen, setIsOpen] = useState(false);

    return (
      <>
        <Button onClick={() => setIsOpen(true)}>Open Modal</Button>
        <Modal isOpen={isOpen} onClose={() => setIsOpen(false)} ariaLabel="Example modal">
          <ModalHeader>
            <h2 className="text-lg font-semibold">Modal Title</h2>
            <ModalCloseButton onClick={() => setIsOpen(false)} />
          </ModalHeader>
          <ModalBody>This is a simple modal dialog with example content.</ModalBody>
          <ModalFooter>
            <Button variant="secondary" onClick={() => setIsOpen(false)}>
              Cancel
            </Button>
            <Button variant="primary" onClick={() => setIsOpen(false)}>
              Confirm
            </Button>
          </ModalFooter>
        </Modal>
      </>
    );
  },
};

export const Confirmation: Story = {
  render: () => {
    const [isOpen, setIsOpen] = useState(false);

    return (
      <>
        <Button variant="danger" onClick={() => setIsOpen(true)}>
          Delete Item
        </Button>
        <Modal isOpen={isOpen} onClose={() => setIsOpen(false)} ariaLabel="Delete confirmation">
          <ModalHeader>
            <h2 className="text-lg font-semibold text-red-600">Confirm Delete</h2>
            <ModalCloseButton onClick={() => setIsOpen(false)} />
          </ModalHeader>
          <ModalBody>
            <p className="text-gray-700">Are you sure you want to delete this item? This action cannot be undone.</p>
          </ModalBody>
          <ModalFooter>
            <Button variant="secondary" onClick={() => setIsOpen(false)}>
              Cancel
            </Button>
            <Button variant="danger" onClick={() => setIsOpen(false)}>
              Delete
            </Button>
          </ModalFooter>
        </Modal>
      </>
    );
  },
};

export const LongContent: Story = {
  render: () => {
    const [isOpen, setIsOpen] = useState(false);

    return (
      <>
        <Button onClick={() => setIsOpen(true)}>Open Modal with Long Content</Button>
        <Modal isOpen={isOpen} onClose={() => setIsOpen(false)} ariaLabel="Modal with long content">
          <ModalHeader>
            <h2 className="text-lg font-semibold">Terms and Conditions</h2>
            <ModalCloseButton onClick={() => setIsOpen(false)} />
          </ModalHeader>
          <ModalBody className="space-y-4">
            <p>
              Lorem ipsum dolor sit amet, consectetur adipiscing elit. Sed do eiusmod tempor incididunt ut labore et dolore
              magna aliqua.
            </p>
            <p>
              Ut enim ad minim veniam, quis nostrud exercitation ullamco laboris nisi ut aliquip ex ea commodo consequat.
            </p>
            <p>
              Duis aute irure dolor in reprehenderit in voluptate velit esse cillum dolore eu fugiat nulla pariatur.
            </p>
            <p>Excepteur sint occaecat cupidatat non proident, sunt in culpa qui officia deserunt mollit anim id est laborum.</p>
          </ModalBody>
          <ModalFooter>
            <Button variant="secondary" onClick={() => setIsOpen(false)}>
              Decline
            </Button>
            <Button variant="primary" onClick={() => setIsOpen(false)}>
              Accept
            </Button>
          </ModalFooter>
        </Modal>
      </>
    );
  },
};
