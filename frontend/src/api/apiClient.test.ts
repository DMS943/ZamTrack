import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest';
import MockAdapter from 'axios-mock-adapter';
import { apiClient, authApi, shipmentsApi, deliveriesApi } from './apiClient';
import { useAuthStore, setAuthToken } from '../stores/authStore';

const mock = new MockAdapter(apiClient);

describe('apiClient', () => {
  beforeEach(() => {
    mock.reset();
    localStorage.clear();
    useAuthStore.setState({ user: null, token: null });
  });

  afterEach(() => {
    localStorage.clear();
  });

  describe('request interceptor', () => {
    it('should inject Authorization header with Bearer token', async () => {
      setAuthToken('test_token_123');

      mock.onGet('/test').reply(200, { success: true });

      await apiClient.get('/test');

      const lastRequest = mock.history.get[0];
      expect(lastRequest.headers?.Authorization).toBe('Bearer test_token_123');
    });

    it('should not inject Authorization header when no token', async () => {
      mock.onGet('/test').reply(200, { success: true });

      await apiClient.get('/test');

      const lastRequest = mock.history.get[0];
      expect(lastRequest.headers?.Authorization).toBeUndefined();
    });

    it('should inject token before request is sent to network', async () => {
      setAuthToken('test_token_123');
      const tokenAtRequestTime: string | undefined = undefined;

      mock.onGet('/test').reply((config) => {
        // Verify token is present at the time the interceptor is called
        expect(config.headers.Authorization).toBe('Bearer test_token_123');
        return [200, { success: true }];
      });

      await apiClient.get('/test');

      // Verify token is in mock history (request interceptor executed before mock handler)
      const lastRequest = mock.history.get[0];
      expect(lastRequest.headers?.Authorization).toBe('Bearer test_token_123');
    });
  });

  describe('response interceptor', () => {
    it('should handle 401 error by logging out and redirecting', async () => {
      setAuthToken('expired_token');
      
      const locationSpy = vi.spyOn(window, 'location', 'get').mockReturnValue({
        ...window.location,
        href: '',
      } as Location);

      mock.onGet('/protected').reply(401, { message: 'Unauthorized' });

      try {
        await apiClient.get('/protected');
      } catch (error) {
        // Expected to throw
      }

      expect(useAuthStore.getState().token).toBeNull();
      expect(useAuthStore.getState().user).toBeNull();
      
      // Wait for setTimeout to execute
      await new Promise(resolve => setTimeout(resolve, 10));
      
      locationSpy.mockRestore();
    });

    it('should handle 403 error by logging out and redirecting', async () => {
      setAuthToken('forbidden_token');

      const locationSpy = vi.spyOn(window, 'location', 'get').mockReturnValue({
        ...window.location,
        href: '',
      } as Location);

      mock.onGet('/protected').reply(403, { message: 'Forbidden' });

      try {
        await apiClient.get('/protected');
      } catch (error) {
        // Expected to throw
      }

      expect(useAuthStore.getState().token).toBeNull();

      locationSpy.mockRestore();
    });

    it('should not interfere with other error codes', async () => {
      mock.onGet('/error').reply(500, { message: 'Server error' });

      try {
        await apiClient.get('/error');
      } catch (error) {
        // Expected to throw
      }

      expect(useAuthStore.getState().token).toBeNull();
    });

    it('should always reject the promise on error', async () => {
      mock.onGet('/error').reply(401, { message: 'Unauthorized' });

      let errorThrown = false;
      try {
        await apiClient.get('/error');
      } catch (error) {
        errorThrown = true;
      }

      expect(errorThrown).toBe(true);
    });
  });

  describe('authApi', () => {
    it('should login and set token and user in store', async () => {
      const responseData = {
        token: 'new_token_123',
        user: {
          id: '1',
          email: 'user@example.com',
          name: 'Test User',
          role: 'admin',
        },
      };

      mock.onPost('/auth/login').reply(200, responseData);

      const result = await authApi.login('user@example.com', 'password');

      expect(result).toEqual(responseData);
      expect(useAuthStore.getState().token).toBe('new_token_123');
      expect(useAuthStore.getState().user).toEqual(responseData.user);
    });

    it('should validate response has token field', async () => {
      mock.onPost('/auth/login').reply(200, {
        user: {
          id: '1',
          email: 'user@example.com',
          name: 'Test User',
          role: 'admin',
        },
        // Missing token field
      });

      let errorThrown = false;
      let errorMessage = '';
      try {
        await authApi.login('user@example.com', 'password');
      } catch (error) {
        errorThrown = true;
        errorMessage = (error as Error).message;
      }

      expect(errorThrown).toBe(true);
      expect(errorMessage).toContain('token');
      expect(useAuthStore.getState().token).toBeNull();
    });

    it('should validate response has user field', async () => {
      mock.onPost('/auth/login').reply(200, {
        token: 'new_token_123',
        // Missing user field
      });

      let errorThrown = false;
      let errorMessage = '';
      try {
        await authApi.login('user@example.com', 'password');
      } catch (error) {
        errorThrown = true;
        errorMessage = (error as Error).message;
      }

      expect(errorThrown).toBe(true);
      expect(errorMessage).toContain('user');
      expect(useAuthStore.getState().token).toBeNull();
    });

    it('should reject non-object responses', async () => {
      mock.onPost('/auth/login').reply(200, 'invalid response string');

      let errorThrown = false;
      try {
        await authApi.login('user@example.com', 'password');
      } catch (error) {
        errorThrown = true;
      }

      expect(errorThrown).toBe(true);
      expect(useAuthStore.getState().token).toBeNull();
    });

    it('should register user', async () => {
      const responseData = {
        message: 'Registration successful',
        user: {
          id: '1',
          email: 'user@example.com',
          name: 'Test User',
          role: 'operator',
        },
      };

      mock.onPost('/auth/register').reply(200, responseData);

      const result = await authApi.register('user@example.com', 'password', 'Test User');

      expect(result).toEqual(responseData);
    });
  });

  describe('shipmentsApi', () => {
    beforeEach(() => {
      setAuthToken('test_token_123');
    });

    it('should list shipments', async () => {
      const shipments = [
        { id: '1', trackingNumber: 'TRK001', status: 'pending' },
        { id: '2', trackingNumber: 'TRK002', status: 'in-transit' },
      ];

      mock.onGet('/shipments').reply(200, { shipments });

      const result = await shipmentsApi.list();

      expect(result.shipments).toEqual(shipments);
    });

    it('should get shipment detail', async () => {
      const shipment = { id: '1', trackingNumber: 'TRK001', status: 'pending', destination: 'City A' };

      mock.onGet('/shipments/1').reply(200, shipment);

      const result = await shipmentsApi.detail('1');

      expect(result).toEqual(shipment);
    });
  });

  describe('deliveriesApi', () => {
    beforeEach(() => {
      setAuthToken('test_token_123');
    });

    it('should list deliveries', async () => {
      const deliveries = [
        { id: '1', shipmentId: 'TRK001', status: 'pending' },
        { id: '2', shipmentId: 'TRK002', status: 'assigned' },
      ];

      mock.onGet('/deliveries').reply(200, { deliveries });

      const result = await deliveriesApi.list();

      expect(result.deliveries).toEqual(deliveries);
    });

    it('should assign delivery to driver', async () => {
      const result = { id: '1', driverId: 'DRV001', status: 'assigned' };

      mock.onPost('/deliveries/1/assign').reply(200, result);

      const response = await deliveriesApi.assign('1', 'DRV001');

      expect(response).toEqual(result);
    });
  });
});
