// This file verifies that all components are properly exported
import {
  Button,
  Input,
  Textarea,
  Card,
  CardHeader,
  CardBody,
  CardFooter,
  Modal,
  ModalHeader,
  ModalBody,
  ModalFooter,
  ModalCloseButton,
  Badge,
  Dropdown,
  Tabs,
  Alert,
} from './index';

describe('Component exports', () => {
  it('should export all components', () => {
    expect(Button).toBeDefined();
    expect(Input).toBeDefined();
    expect(Textarea).toBeDefined();
    expect(Card).toBeDefined();
    expect(CardHeader).toBeDefined();
    expect(CardBody).toBeDefined();
    expect(CardFooter).toBeDefined();
    expect(Modal).toBeDefined();
    expect(ModalHeader).toBeDefined();
    expect(ModalBody).toBeDefined();
    expect(ModalFooter).toBeDefined();
    expect(ModalCloseButton).toBeDefined();
    expect(Badge).toBeDefined();
    expect(Dropdown).toBeDefined();
    expect(Tabs).toBeDefined();
    expect(Alert).toBeDefined();
  });
});
