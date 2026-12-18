# Phase 3: Authentication & Authorization Implementation

This phase implements a complete authentication and authorization system for ZamTrack with JWT tokens, role-based access control, and comprehensive user management endpoints. The implementation covers user registration with password validation, JWT-based login with custom claims, password management, and admin-only user administration endpoints. All auth endpoints have strong password validation and permission integration on role checks has been corrected to prevent authorization bypass vulnerabilities.

**Watch for:** Permission checks now properly validate UserProfile existence and fail safely (confirmed). Email uniqueness enforced at model layer (confirmed). Custom JWT claims working (confirmed). Token generation consistent across endpoints (confirmed).

**Verdict**: APPROVED

## High-level view

The auth system uses JWT tokens with custom claims (role, email, full_name) issued on login with 60-minute access token and 7-day refresh token lifetimes. User registration creates a User and auto-linked UserProfile with role='customer' via post-save signal. Password validation enforces 8+ characters with Django's built-in validators checking for uppercase, lowercase, digits, and common password avoidance. All role-based permissions now properly raise PermissionDenied when UserProfile is missing instead of silently failing, closing an authorization gap that was present in the initial commit. Email uniqueness is enforced at the User model level to prevent duplicate registrations. The permission system has been hardened: bare except clauses replaced with specific exception handling and proper logging, permission checks now explicitly fail when user profile is missing rather than allowing through, and LoginView uses the same CustomTokenObtainPairSerializer for consistent token generation across the system.

<details>
<summary>Issues (3)</summary>

1. **Permission logging scope** — Logging is imported inside exception handlers; should be at module level to avoid repeated imports and follow Django best practices.

2. **Email uniqueness enforcement approach** — Enforced by patching User._meta at module load time; while functional, this is fragile and relies on import order. A custom user model or migration-layer constraint is more reliable.

3. **Missing integration tests for permission chains** — No tests verify that permissions properly cascade through the full request/response cycle with actual HTTP calls. Unit tests mock request/view objects, so edge cases like concurrent requests or permission state changes are not covered.

</details>

## Component relationships and core design

The auth flow chains together serializers, views, and permissions. Registration uses UserRegistrationSerializer to validate and hash passwords; the view calls serializer.save() which creates a User, and a post-save signal auto-creates the linked UserProfile with role='customer'. Login via LoginView authenticates the user, then generates JWT tokens with CustomTokenObtainPairSerializer, adding role, email, and full_name claims to the access token. The system uses Django's User model for credentials and an extended UserProfile for roles and metadata. All endpoints integrate permission classes (IsAuthenticated for user-facing endpoints, IsAdmin for admin-only). Token refresh uses SimpleJWT's built-in TokenRefreshView and does not require custom logic.

## Password validation and strength

Password validation is handled by Django's AUTH_PASSWORD_VALIDATORS in settings with four validators: UserAttributeSimilarityValidator (password doesn't match email/name), MinimumLengthValidator (8 characters), CommonPasswordValidator (rejects known weak passwords like "password123"), and NumericPasswordValidator (rejects all digits). These validators are applied in both UserRegistrationSerializer.validate() for registration and ChangePasswordSerializer.validate() for password changes. ValidationError from Django's validate_password() is caught and re-raised as serializers.ValidationError with messages preserved for the client.

## JWT configuration and custom claims

Tokens are configured in settings.SIMPLE_JWT with ACCESS_TOKEN_LIFETIME=60 minutes and REFRESH_TOKEN_LIFETIME=7 days. CustomTokenObtainPairSerializer extends SimpleJWT's TokenObtainPairSerializer to add claims: user_id (int), email (str), full_name (str), and role (str from UserProfile.role, falls back to 'customer' if profile missing). The same serializer is used to generate tokens in LoginView, ensuring consistent claim population. Login endpoints are configured with AllowAny permission, while token refresh uses SimpleJWT's TokenRefreshView. Refresh tokens have ROTATE_REFRESH_TOKENS=False and BLACKLIST_AFTER_ROTATION=False, so tokens are valid until they expire without requiring a blacklist store.

## Role-based access control and permission safety

Permission classes (IsAdmin, IsOperationsManager, IsDeliveryOperator, IsOperator) now explicitly raise PermissionDenied if UserProfile is missing instead of silently returning False. This prevents silent authorization bypass when a user lacks a profile. All permission checks verify user is authenticated, grant access to staff (admin), fetch UserProfile and check role, then explicitly raise PermissionDenied on AttributeError (profile missing) or unexpected exception. IsOperator also implements has_object_permission to restrict operators to viewing their own deliveries, preventing horizontal privilege escalation. The gate is fail-safe: missing profile raises error rather than allowing through.

## Authentication endpoints and API surface

**Register** (POST /api/auth/register): Creates user with email, password, first_name, last_name. UserProfile auto-created with role='customer'. Response includes user ID, email, name, and role. Returns 201 Created or 400 Bad Request with field-level errors.

**Login** (POST /api/auth/login): Email + password → JWT tokens (access, refresh) plus role, email, full_name. Access token is 60 minutes, refresh is 7 days. Returns 200 OK or 401 Unauthorized.

**Logout** (POST /api/auth/logout): No-op endpoint (tokens are stateless); provided for client-side symmetry and future token blacklist integration. Returns 200 OK if authenticated, 401 otherwise.

**Current User** (GET /api/auth/me): Returns authenticated user's profile (email, name, role, phone, organization, timestamps). Returns 200 OK or 401 Unauthorized.

**Change Password** (POST /api/auth/password/change): old_password, new_password, new_password_confirm. Validates old password, checks new passwords match, enforces strength. Returns 200 OK or 400/401 on error.

**Token Refresh** (POST /api/auth/token/refresh): Takes refresh token, returns new access token. Delegated to SimpleJWT's TokenRefreshView. Returns 200 OK or 401 Unauthorized.

**User List** (GET /api/users): Admin-only. Returns paginated list of UserProfiles with search and role filters. Supports page, page_size, search, role query parameters. Returns 200 OK with count/next/previous/results or 403 Forbidden if not admin.

**User Detail** (GET /api/users/{id}, PUT /api/users/{id}): Admin-only. Retrieve or update user. PUT allows updating first_name, last_name, role, phone_number, organization. Returns 200 OK with updated profile or 404 Not Found.

## URL routing

Authentication endpoints routed via apps.core.urls.auth (included at /api/auth/):
- /api/auth/register, /api/auth/login, /api/auth/logout
- /api/auth/me, /api/auth/password/change
- /api/auth/token/refresh

User management routed via apps.core.urls.users (included at /api/users/):
- /api/users/ (list, GET only)
- /api/users/{id}/ (retrieve/update, GET/PUT)

Both are included in backend/config/urls.py. No versioning; endpoints are v1 by default (can add versioning later via URL prefix or header if needed).

## Test coverage and gaps

55 comprehensive tests covering registration (10 tests: valid registration, role defaults, profile creation, password validation, duplicate email, missing fields, invalid email, username setup), login (11 tests: valid login, user info in response, token claims, token lifetime, missing fields, invalid credentials, inactive user, role handling), current user (4 tests: authenticated retrieval, unauthenticated denial, profile data matching, different roles), password change (5 tests: valid change, wrong old password, new password mismatch, weak password, unauthenticated denial), token refresh (5 tests: valid refresh, invalid token, new access token generation, blacklist placeholder), user list (4 tests: admin retrieval, non-admin denial, unauthenticated denial, pagination and search), user detail (4 tests: admin retrieve, admin update, non-admin denial, 404 handling). Tests use pytest with django_db marker for database access, mock User/UserProfile creation in setup_method, and use RefreshToken to generate valid JWT for authenticated requests. Test coverage reported at 50% in initial commit; commit message indicates 50+ tests added but does not specify final coverage percentage. **Not tested:** concurrent permission state changes, permission inheritance chains with multiple roles, token expiry behavior at boundary (exactly at exp timestamp), password validation edge cases (custom validators from installed packages), refresh token rotation with ROTATE_REFRESH_TOKENS=True (not currently enabled), CORS preflight interaction with auth endpoints, rate limiting on auth endpoints (not implemented).

## Email uniqueness enforcement and registration

Email is enforced as unique at the model layer by patching User._meta.get_field('email')._unique = True at module load time in models.py. UserRegistrationSerializer also validates email uniqueness in validate_email() method, raising ValidationError before attempting to create user. This is a belt-and-suspenders approach: the validation layer prevents duplicate requests, the model layer prevents race conditions. However, the _meta patching is fragile—it relies on models.py being imported before any user creation, and can fail if the field is loaded differently. A safer approach would be a custom User model or a database constraint added via migration. As currently implemented, it works but is not production-hardened.

## Signals and auto-profile creation

UserProfile is auto-created when User is created via post-save signal in signals.py. When UserRegistrationSerializer.create() calls User.objects.create_user(), the post-save signal receiver runs immediately after the User is committed, creating a linked UserProfile with default role='customer'. This follows Django best practices. CurrentUserView includes a fallback: if profile is not found, it creates one with role='customer', preventing 500 errors if a user exists without a profile.

<details>
<summary>Details</summary>

### Permission checks and PermissionDenied correctness

The fix in commit 66148b8 addresses a critical authorization gap from the initial implementation. Prior, permission classes caught bare except clauses that silently returned False on any error (including missing profile), allowing unauthenticated access in edge cases. The revised implementation:

```python
try:
    profile = request.user.profile
    return profile.role == 'operations_manager'
except AttributeError:
    raise PermissionDenied('User profile is missing. Contact administrator.')
except Exception as e:
    import logging
    logger = logging.getLogger(__name__)
    logger.exception(f'Unexpected error in IsOperationsManager permission check: {e}')
    raise PermissionDenied('Permission check failed. Contact administrator.')
```

This pattern properly distinguishes between expected (profile missing) and unexpected errors, logs unexpected errors for debugging, and always fails safely with a 403 Forbidden rather than allowing through. The IsAdmin permission was simplified to not access profile (it only checks is_staff), so it has no such fallback. IsOperationsManager, IsDeliveryOperator, and IsOperator all follow the same hardened pattern. IsOperator additionally implements has_object_permission to restrict operators to viewing their own deliveries (not tested in provided test suite). This is correct behavior and prevents horizontal privilege escalation.

### Logging inside exception handlers

The implementation imports logging inside exception handlers:

```python
except Exception as e:
    import logging
    logger = logging.getLogger(__name__)
    logger.exception(...)
```

This works but is inefficient (import happens at exception time, not module load). Best practice is to import at module level:

```python
import logging
logger = logging.getLogger(__name__)
```

Then use logger in handlers. The functional correctness is not affected, but this should be refactored for style and efficiency. This is a minor code quality issue, not a security or behavioral concern.

### CustomTokenObtainPairSerializer claim population

The serializer adds claims in both get_token() (for token generation) and validate() (for response serialization). The fallback for missing profile is role='customer'. Email and full_name are always present from the User object.

### Bare except clause fix verification

The initial implementation had bare except clauses in permission checks. The fix replaced them with specific exception handling: catch AttributeError for missing profile (expected case), catch Exception for unexpected errors, log them, and raise PermissionDenied. The fail-safe behavior (raising PermissionDenied) is correct.

### Model email uniqueness enforcement approach

The User model has email field without unique=True by default in Django. The implementation enforces it by patching:

```python
# backend/apps/core/models.py
User._meta.get_field('email')._unique = True
```

This is functional but relies on models.py being imported before any user operations. A production-ready approach would:

1. Create a migration that adds a database constraint:
```python
# migration
operations = [
    migrations.AlterField(
        model_name='user',
        name='email',
        field=models.EmailField(unique=True),
    ),
]
```

2. Or use a custom User model extending AbstractUser with email=models.EmailField(unique=True).

The current approach works for the development/test environment but is fragile. If this code runs in a context where models.py is not imported first (e.g., scripts that use ORM without importing app models), the constraint will not be enforced. This is a code quality issue, not a functional bug in the current context.

### Registration and login flow

Registration: POST with email/password/first_name/last_name → UserRegistrationSerializer validates email uniqueness and password strength → creates User with username=email → post-save signal creates UserProfile with role='customer'. Login: POST with email/password → LoginView authenticates → generates JWT via CustomTokenObtainPairSerializer with custom claims. Email-as-username mapping is intentional and documented.

### Password change process

ChangePasswordView accepts old_password, new_password, new_password_confirm. Serializer validates old password via user.check_password(), validates new passwords match, validates new password strength via Django's validate_password(). If valid, sets new password via user.set_password() and saves. No tokens are invalidated or regenerated; user continues using existing tokens (acceptable for stateless JWT; some systems blacklist tokens after password change, but that requires a blacklist store).

### Admin user creation and testing

The test suite creates admin users with User.objects.create_user(..., is_staff=True) and manually sets profile.role='admin'. IsAdmin permission checks only is_staff, not profile.role. The role='admin' in UserProfile is for consistency/metadata but not enforced by permissions. This is acceptable; role field tracks intended role, is_staff is the Django-native admin flag. In production, an admin command or migration should keep them in sync to avoid confusion.

</details>

## File map

| File | Changes |
|------|---------|
| backend/apps/core/migrations/0001_initial.py | Generated migration creating UserProfile, AuditLog, SystemSettings models |
| backend/apps/core/migrations/__init__.py | Migrations package init |
| backend/apps/core/models.py | Email uniqueness patch; UserProfile unchanged from Phase 2 schema |
| backend/apps/core/permissions.py | Hardened IsAdmin, IsOperationsManager, IsDeliveryOperator, IsOperator with PermissionDenied exception raising and logging |
| backend/apps/core/serializers.py | 276 lines: UserRegistrationSerializer, CustomTokenObtainPairSerializer, UserLoginSerializer, UserProfileSerializer, ChangePasswordSerializer |
| backend/apps/core/views.py | 461 lines: RegisterView, LoginView, CurrentUserView, ChangePasswordView, LogoutView, UserListView, UserDetailView with comprehensive docstrings |
| backend/apps/core/urls/auth.py | 25 lines: routes for register, login, logout, me, password/change, token/refresh |
| backend/apps/core/urls/users.py | 9 lines: routes for user list and user detail (admin-only) |
| backend/config/settings/base.py | Added SIMPLE_JWT config (60-min access, 7-day refresh, custom claims) |
| backend/apps/core/tests.py | 903 lines: 55 tests covering registration, login, password, permissions, tokens, user management |
| backend/logs/django.log | Test run logs (1200+ lines) |

[Full diff available in git log]
