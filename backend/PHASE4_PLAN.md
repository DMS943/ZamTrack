# Phase 4: Shipment Management API Implementation Plan

## Overview
Implement a complete REST API for shipment management with filtering, searching, pagination, permissions, and status transition validation. The API will follow RESTful principles using Django REST Framework's ModelViewSet with custom business logic for shipment state management.

## Project Context
- **Framework**: Django 4.2.8 + Django REST Framework 3.14.0
- **Database**: PostgreSQL (psycopg2)
- **Testing**: pytest with pytest-django, coverage target >85%
- **Filtering**: django-filter 23.4, SearchFilter, OrderingFilter
- **Authentication**: djangorestframework-simplejwt
- **Permissions**: Custom role-based (admin, operations_manager, delivery_operator)

## Status Machine & Transitions
The Shipment model implements a strict state machine with valid transitions:

```
PENDING      → CONFIRMED, CANCELLED
CONFIRMED    → PICKED_UP, CANCELLED
PICKED_UP    → IN_TRANSIT, DELAYED
IN_TRANSIT   → OUT_FOR_DELIVERY, DELAYED
OUT_FOR_DELIVERY → DELIVERED, DELAYED
DELIVERED    → (terminal, no transitions)
DELAYED      → IN_TRANSIT, OUT_FOR_DELIVERY, CANCELLED
CANCELLED    → (terminal, no transitions)
```

Each transition is validated before allowing status changes. Soft delete is implemented as CANCELLED status.

## Implementation Plan

### 1. Create ShipmentFilter in filters.py
   Add comprehensive filtering and searching using django-filter.
   
   **Files**: `apps/shipments/filters.py`
   
   **What to do**:
   - Create `ShipmentFilter` class with:
     - `status`: CharFilter for exact status match
     - `customer`: ModelChoiceFilter for customer FK
     - `created_at`: DateFromToRangeFilter for date range filtering
     - `expected_delivery_date`: DateFromToRangeFilter for expected delivery range
     - `origin`: CharFilter (icontains) for case-insensitive location search
     - `destination`: CharFilter (icontains) for case-insensitive location search
     - Custom method filters: `is_delayed`, `is_delivered`, `overdue`
   - Configure search fields: tracking_reference, sender_name, recipient_name, origin, destination
   - Configure ordering fields: created_at, status, expected_delivery_date, weight_kg
   
   **Verify**: 
   ```
   pytest apps/shipments/tests.py::ShipmentFilterTests -v
   ```
   Expected: All filter tests pass (create basic filter tests first).

---

### 2. Implement ShipmentViewSet in views.py
   Create the main API viewset with CRUD operations, permissions, and custom actions.
   
   **Files**: `apps/shipments/views.py`
   
   **What to do**:
   - Create `ShipmentViewSet(ModelViewSet)` with:
     - `queryset = Shipment.objects.all().select_related('customer', 'created_by')`
     - Use `ShipmentListSerializer` for list actions, `ShipmentSerializer` for detail/create/update
     - Set `filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]`
     - Configure `filterset_class = ShipmentFilter`
     - Configure `search_fields = ['tracking_reference', 'sender_name', 'recipient_name', 'origin', 'destination']`
     - Configure `ordering_fields = ['created_at', 'status', 'expected_delivery_date']`
     - Configure `ordering = ['-created_at']`
     - Set pagination via REST_FRAMEWORK settings (default 20 per page)
   
   - Implement permission logic:
     - `list()` and `retrieve()`: IsAuthenticated
     - `create()`, `update()`, `partial_update()`: IsOperationsManager
     - `destroy()`: IsOperationsManager (uses soft delete via status=CANCELLED)
   
   - Override `perform_create()` to set `created_by = request.user`
   
   - Override `perform_destroy()` to call a soft delete method instead of hard delete
   
   - Add custom action `@action(detail=True, methods=['post'], permission_classes=[IsOperationsManager | IsDeliveryOperator])` for status update:
     - `POST /api/shipments/{id}/status/`
     - Accept `{"new_status": "CONFIRMED"}` in request body
     - Validate status transition before updating
     - Create ShipmentEvent for the transition
     - Return the updated shipment
     - Return 400 if transition is invalid
   
   - Add custom action `@action(detail=True, methods=['get'])` for events:
     - `GET /api/shipments/{id}/events/`
     - Return shipment's ShipmentEvent history
     - Use ShipmentEventSerializer
   
   **Verify**: 
   ```
   pytest apps/shipments/tests.py::ShipmentViewSetTests -v
   ```
   Expected: CRUD tests, permission tests, custom action tests all pass.

---

### 3. Set up URL routing in urls.py
   Configure SimpleRouter with the ShipmentViewSet.
   
   **Files**: `apps/shipments/urls.py`
   
   **What to do**:
   - Import SimpleRouter from rest_framework.routers
   - Import ShipmentViewSet from views
   - Create router = SimpleRouter()
   - Register: router.register(r'', ShipmentViewSet, basename='shipment')
   - Set urlpatterns = router.urls
   - Router auto-generates:
     - GET /api/shipments/ (list)
     - POST /api/shipments/ (create)
     - GET /api/shipments/{id}/ (retrieve)
     - PUT /api/shipments/{id}/ (update)
     - PATCH /api/shipments/{id}/ (partial_update)
     - DELETE /api/shipments/{id}/ (destroy - soft delete)
     - POST /api/shipments/{id}/status/ (custom)
     - GET /api/shipments/{id}/events/ (custom)
   
   **Verify**: 
   ```
   python manage.py show_urls | grep shipments
   ```
   Expected: All 8 endpoints listed with correct HTTP methods.

---

### 4. Configure REST Framework settings
   Update Django settings to enable filtering, pagination, and permissions globally.
   
   **Files**: `config/settings/base.py`
   
   **What to do**:
   - Ensure REST_FRAMEWORK dict includes:
     ```python
     'DEFAULT_FILTER_BACKENDS': [
         'django_filters.rest_framework.DjangoFilterBackend',
         'rest_framework.filters.SearchFilter',
         'rest_framework.filters.OrderingFilter',
     ],
     'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
     'PAGE_SIZE': 20,
     'DEFAULT_AUTHENTICATION_CLASSES': [
         'rest_framework_simplejwt.authentication.JWTAuthentication',
     ],
     'DEFAULT_PERMISSION_CLASSES': [
         'rest_framework.permissions.IsAuthenticated',
     ],
     ```
   - If not present, add these settings
   - Verify 'django_filters' is in INSTALLED_APPS
   
   **Verify**: 
   ```
   python manage.py shell -c "from django.conf import settings; print(settings.REST_FRAMEWORK['DEFAULT_FILTER_BACKENDS'])"
   ```
   Expected: Output shows all three backends configured.

---

### 5. Create comprehensive test suite for ViewSet
   Add tests covering all endpoints, permissions, filters, pagination, and edge cases.
   
   **Files**: `apps/shipments/tests.py` (append new test classes)
   
   **What to do**:
   - Add `ShipmentViewSetListTests` class:
     - Test GET /api/shipments/ returns paginated results
     - Test pagination with page=1, page=2
     - Test default page size is 20
     - Test filtering by status: ?status=PENDING
     - Test filtering by customer: ?customer={id}
     - Test filtering by date range: ?created_at_after=2024-01-01
     - Test searching: ?search=ZAM-20241218
     - Test ordering: ?ordering=created_at, ?ordering=-created_at
     - Test combined filter+search+ordering
     - Test 1000+ shipments performance (should return quickly)
   
   - Add `ShipmentViewSetCreateTests` class:
     - Test POST /api/shipments/ creates shipment with IsOperationsManager
     - Test automatic tracking_reference generation
     - Test initial PENDING event creation
     - Test rejection if not IsOperationsManager (401/403)
     - Test required fields validation
     - Test automatic created_by assignment
   
   - Add `ShipmentViewSetRetrieveTests` class:
     - Test GET /api/shipments/{id}/ returns full detail
     - Test nested events are included
     - Test nested customer_name is included
     - Test 404 for non-existent shipment
   
   - Add `ShipmentViewSetUpdateTests` class:
     - Test PUT /api/shipments/{id}/ updates shipment
     - Test valid status transition creates event
     - Test invalid status transition returns 400
     - Test rejection if not IsOperationsManager (401/403)
     - Test partial update (PATCH) works
   
   - Add `ShipmentViewSetDeleteTests` class:
     - Test DELETE /api/shipments/{id}/ soft deletes (sets status=CANCELLED)
     - Test shipment still exists in DB with status=CANCELLED
     - Test rejection if not IsOperationsManager (401/403)
     - Test cannot delete already DELIVERED or CANCELLED shipment
   
   - Add `ShipmentStatusActionTests` class:
     - Test POST /api/shipments/{id}/status/ with valid transition
     - Test response includes updated shipment
     - Test event is created with transition details
     - Test invalid transition returns 400
     - Test requires IsOperationsManager or IsDeliveryOperator
     - Test permission check for IsDeliveryOperator role
   
   - Add `ShipmentEventsActionTests` class:
     - Test GET /api/shipments/{id}/events/ returns event history
     - Test events ordered by -timestamp
     - Test multiple events are all returned
     - Test event includes created_by_user
   
   - Add `ShipmentFilterTests` class:
     - Test is_delayed custom filter
     - Test is_delivered custom filter
     - Test overdue custom filter (expected_delivery_date < now and status != DELIVERED)
   
   - Add `ShipmentPermissionTests` class:
     - Test unauthenticated user cannot list (401)
     - Test customer user can list (IsAuthenticated only)
     - Test only IsOperationsManager can create
     - Test only IsOperationsManager can update
     - Test only IsOperationsManager can delete
     - Test IsDeliveryOperator can update status but not full update
   
   - Add `ShipmentEdgeCaseTests` class:
     - Test duplicate tracking_reference is impossible
     - Test customer FK protect prevents customer delete
     - Test cascading delete of events when shipment deleted
     - Test cannot transition DELIVERED to any status
     - Test cannot transition CANCELLED to any status
     - Test DELAYED allows multiple transitions
   
   - Add `ShipmentPerformanceTests` class:
     - Test filtering 1000+ shipments completes in <1s
     - Test search across 1000+ shipments completes in <1s
     - Test pagination with 1000+ shipments
   
   **Verify**: 
   ```
   pytest apps/shipments/tests.py -v --cov=apps.shipments --cov-report=term-missing
   ```
   Expected: All tests pass, coverage ≥85%.

---

### 6. Test API endpoints manually (integration)
   Verify endpoints work via REST client (curl, Postman, or VS Code REST Client).
   
   **What to do**:
   - Start dev server: `python manage.py runserver`
   - Test list endpoint: GET http://localhost:8000/api/shipments/
   - Test create: POST with valid JSON
   - Test retrieve: GET with ID
   - Test update: PUT/PATCH
   - Test status action: POST /api/shipments/{id}/status/
   - Test events action: GET /api/shipments/{id}/events/
   - Test filters: ?status=PENDING, ?search=ZAM, ?ordering=-created_at
   - Test permissions: Try without auth token (should 401)
   
   **Verify**: 
   ```
   python manage.py runserver
   # In another terminal:
   curl -H "Authorization: Bearer <token>" http://localhost:8000/api/shipments/ | jq
   ```
   Expected: Valid JSON response with shipments array.

---

### 7. Enhance serializers with validation hooks (if needed)
   Update serializers.py with any additional validation or computed fields.
   
   **Files**: `apps/shipments/serializers.py`
   
   **What to do**:
   - Review ShipmentSerializer for any missing validation methods
   - Add `validate_expected_delivery_date()` to ensure it's not in the past
   - Add `validate()` method to ensure sender ≠ recipient
   - Add `validate()` method to ensure origin ≠ destination (optional business rule)
   - Ensure status transitions are validated in serializer (already done)
   - Ensure initial PENDING event is created on create (already done)
   
   **Verify**: 
   ```
   pytest apps/shipments/tests.py::ShipmentSerializerValidationTests -v
   ```
   Expected: All validation tests pass.

---

### 8. Document API endpoints in code/comments
   Add docstrings and comments explaining endpoint behavior.
   
   **Files**: `apps/shipments/views.py`
   
   **What to do**:
   - Add class-level docstring to ShipmentViewSet explaining:
     - List/create/update/delete operations
     - Custom actions (status, events)
     - Permission requirements
     - Filter/search/ordering capabilities
   - Add method-level docstrings for custom actions
   - Add examples of common use cases
   
   **Verify**: 
   ```
   python -c "from apps.shipments.views import ShipmentViewSet; help(ShipmentViewSet)"
   ```
   Expected: Documentation is clear and complete.

---

### 9. Run full test suite and coverage check
   Ensure all tests pass and coverage meets target.
   
   **What to do**:
   - Run full shipments app tests: `pytest apps/shipments/tests.py -v`
   - Check coverage: `pytest apps/shipments/tests.py --cov=apps.shipments --cov-report=term-missing`
   - Fix any failing tests
   - Ensure coverage ≥85%
   - Run all tests to check for integration issues: `pytest apps/ -v`
   
   **Verify**: 
   ```
   pytest apps/shipments/tests.py --cov=apps.shipments --cov-report=term-missing
   ```
   Expected: All tests pass, coverage ≥85%, no coverage gaps in core logic.

---

### 10. Build and deploy verification
   Verify the implementation integrates correctly with the full system.
   
   **What to do**:
   - Run migrations: `python manage.py migrate`
   - Run dev server: `python manage.py runserver`
   - Access API docs: http://localhost:8000/api/docs/
   - Verify ShipmentViewSet appears in Swagger UI
   - Verify endpoints are discoverable and documented
   - Test a complete workflow:
     1. Create a shipment (POST /api/shipments/) → receives PENDING
     2. List shipments (GET /api/shipments/) → see created shipment
     3. Update status to CONFIRMED (POST /api/shipments/{id}/status/)
     4. View events (GET /api/shipments/{id}/events/) → see two events
     5. Verify soft delete (DELETE /api/shipments/{id}/) → status=CANCELLED
   
   **Verify**: 
   ```
   python manage.py runserver
   # Test workflow above via REST client
   ```
   Expected: All endpoints working, drf-spectacular integration complete.

---

## Key Implementation Details

### Soft Delete Strategy
- DELETE endpoint sets `status='CANCELLED'` instead of hard deleting
- Shipment remains in DB for audit/history purposes
- CANCELLED is a terminal status (no further transitions allowed)
- In list/retrieve, include CANCELLED shipments (no filtering in viewset)
- Optional: Add `is_active` boolean filter if needed later

### Permission Enforcement
```
Endpoint                  | Method | Required Permission
--------------------------|--------|--------------------
/api/shipments/           | GET    | IsAuthenticated
/api/shipments/           | POST   | IsOperationsManager
/api/shipments/{id}/      | GET    | IsAuthenticated
/api/shipments/{id}/      | PUT    | IsOperationsManager
/api/shipments/{id}/      | PATCH  | IsOperationsManager
/api/shipments/{id}/      | DELETE | IsOperationsManager
/api/shipments/{id}/status/ | POST  | IsOperationsManager | IsDeliveryOperator
/api/shipments/{id}/events/ | GET  | IsAuthenticated
```

### Status Transition Validation Flow
1. User sends POST /api/shipments/{id}/status/ with new_status
2. ViewSet calls `shipment.validate_status_transition(new_status)`
3. If invalid, model raises ValidationError
4. ViewSet catches error and returns 400 Bad Request with error message
5. If valid, shipment.status is updated
6. ShipmentEvent is created with previous/new status
7. Response includes updated shipment

### Search & Filter Example Queries
```
GET /api/shipments/?status=PENDING
GET /api/shipments/?customer={id}
GET /api/shipments/?search=ZAM-20241218
GET /api/shipments/?created_at_after=2024-01-01&created_at_before=2024-12-31
GET /api/shipments/?origin=Lusaka
GET /api/shipments/?destination__icontains=Kitwe
GET /api/shipments/?ordering=-created_at
GET /api/shipments/?page=2&page_size=50
GET /api/shipments/?search=John&ordering=status
GET /api/shipments/?is_delayed=true
```

### Event Creation on Actions
- Shipment creation: Create initial PENDING event
- Status update: Create event with previous_status → new_status
- Manual updates (not via status action): Create event if status changed
- All events include created_by user and timestamp

### Performance Considerations
- Use `select_related('customer', 'created_by')` to avoid N+1 queries
- Use `prefetch_related('events')` if loading shipments with events
- Database indexes on status, created_at, customer already exist
- Pagination defaults to 20/page, respects page parameter
- Filtering is done at DB level (not in Python)

---

## Testing Strategy

### Test Coverage Target: >85%

**Core Test Categories**:
1. **Model tests** (10% of tests): Validation, transitions, constraints
2. **Serializer tests** (15% of tests): Field validation, nested serialization, event creation
3. **ViewSet tests** (50% of tests): CRUD, permissions, filters, search, custom actions
4. **Integration tests** (15% of tests): Full workflows, permission enforcement
5. **Edge case tests** (10% of tests): Boundary conditions, race conditions, cascading

**Test Framework**: pytest + pytest-django
**Fixtures**: Use factory-boy for creating test data
**Assertions**: Use pytest assertions and DRF test helpers

### Quick Test Commands
```
# Run all shipment tests
pytest apps/shipments/tests.py -v

# Run with coverage
pytest apps/shipments/tests.py --cov=apps.shipments --cov-report=term-missing

# Run specific test class
pytest apps/shipments/tests.py::ShipmentViewSetListTests -v

# Run specific test
pytest apps/shipments/tests.py::ShipmentViewSetListTests::test_list_paginated -v

# Run with markers (future)
pytest apps/shipments/tests.py -m slow
```

---

## Files Modified/Created Summary

| File | Type | Action | Purpose |
|------|------|--------|---------|
| `apps/shipments/filters.py` | New | Create | ShipmentFilter with search, filters, ordering |
| `apps/shipments/views.py` | New | Create | ShipmentViewSet with CRUD + custom actions |
| `apps/shipments/urls.py` | Modify | Implement | SimpleRouter with ShipmentViewSet registration |
| `apps/shipments/serializers.py` | Modify | Enhance | Add validation hooks if needed |
| `apps/shipments/tests.py` | Modify | Extend | Comprehensive test suite (10 new test classes) |
| `config/settings/base.py` | Modify | Ensure | REST_FRAMEWORK settings for filters/pagination |

---

## Success Criteria

✓ All endpoints respond with correct HTTP status codes
✓ CRUD operations work for authenticated users
✓ Permissions correctly enforce role-based access
✓ Filtering, searching, ordering work as documented
✓ Pagination works with default and custom page sizes
✓ Status transitions validate against state machine
✓ Events are created on status changes
✓ Soft delete sets status to CANCELLED instead of removing data
✓ All tests pass with ≥85% coverage
✓ API documentation is auto-generated by drf-spectacular
✓ Performance is acceptable for 1000+ shipments
✓ Integration tests confirm end-to-end workflows

---

## Deployment Checklist

- [ ] All tests pass locally
- [ ] Coverage ≥85%
- [ ] No hardcoded credentials or secrets
- [ ] API documentation is complete
- [ ] Rate limiting is considered (optional for Phase 4)
- [ ] Logging is in place for auditing
- [ ] Error messages are user-friendly
- [ ] Database migrations are applied
- [ ] Dev server starts without errors
- [ ] Swagger UI accessible and correct
- [ ] Manual workflow test successful

---

## Next Steps (Post-Phase 4)

- Phase 5: Delivery & Operator Management API
- Phase 6: Notifications (Email/SMS on status changes)
- Phase 7: Advanced Analytics & Reporting
- Phase 8: Performance Optimization & Caching
- Phase 9: Mobile App Integration
- Phase 10: Production Deployment & Monitoring
