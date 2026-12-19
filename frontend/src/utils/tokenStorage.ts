const TOKEN_KEY = 'auth_token';

export function getToken(): string | null {
  try {
    return localStorage.getItem(TOKEN_KEY);
  } catch {
    return null;
  }
}

export function setToken(token: string): void {
  try {
    localStorage.setItem(TOKEN_KEY, token);
  } catch {
    console.error('Failed to save token to localStorage');
  }
}

export function removeToken(): void {
  try {
    localStorage.removeItem(TOKEN_KEY);
  } catch {
    console.error('Failed to remove token from localStorage');
  }
}

export function isTokenValid(): boolean {
  const token = getToken();
  if (!token) return false;

  try {
    // Basic JWT validation: check if it has 3 parts separated by dots
    const parts = token.split('.');
    if (parts.length !== 3) return false;

    // Decode and check expiration
    const payload = JSON.parse(atob(parts[1]));
    if (!payload.exp) return false;

    const expirationTime = payload.exp * 1000; // Convert to milliseconds
    return Date.now() < expirationTime;
  } catch {
    return false;
  }
}
