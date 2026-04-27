from django.shortcuts import render
from .models import Masina
from django.http import HttpResponse

def home(request):
    query = request.GET.get("q", "")
    if query:
        masini = Masina.objects.filter(
            marca__icontains=query
        ) | Masina.objects.filter(
            model__icontains=query
        )
    else:
        masini = Masina.objects.all()
    return render(request, "salon_auto.html", {"masini": masini, "query": query})


import inspect
from django.apps import apps
from django.db import models as django_models
from django.shortcuts import render


def relationships(request):
    APP_LABEL = 'main'
    app_models = apps.get_app_config(APP_LABEL).get_models()
    tables = []
    relationships_list = []
    seen_m2m = set()

    for model in app_models:
        table_name = model.__name__
        fields_data = []
        for field in model._meta.get_fields():
            if field.is_relation and field.auto_created and not field.concrete:
                continue
            field_type = type(field).__name__
            field_info = {
                'name': field.name if hasattr(field, 'name') else str(field),
                'type': field_type,
                'is_pk': getattr(field, 'primary_key', False),
                'is_fk': isinstance(field, (
                    django_models.ForeignKey,
                    django_models.OneToOneField,
                    django_models.ManyToManyField,
                )),
            }
            fields_data.append(field_info)

            if isinstance(field, django_models.OneToOneField):
                relationships_list.append({
                    'from_table': table_name,
                    'to_table': field.related_model.__name__,
                    'type': '1:1',
                    'label': '1 — 1',
                    'field_name': field.name,
                    'nullable': field.null,
                })
            elif isinstance(field, django_models.ForeignKey):
                relationships_list.append({
                    'from_table': table_name,
                    'to_table': field.related_model.__name__,
                    'type': '1:N',
                    'label': '1 — ∞',
                    'field_name': field.name,
                    'nullable': field.null,
                })
            elif isinstance(field, django_models.ManyToManyField):
                key = tuple(sorted([table_name, field.related_model.__name__]))
                if key not in seen_m2m:
                    seen_m2m.add(key)
                    through = field.remote_field.through.__name__ if field.remote_field.through else None
                    relationships_list.append({
                        'from_table': table_name,
                        'to_table': field.related_model.__name__,
                        'type': 'M:N',
                        'label': '∞ — ∞',
                        'field_name': field.name,
                        'nullable': False,
                        'through': through,
                    })

        tables.append({
            'name': table_name,
            'fields': fields_data,
            'db_table': model._meta.db_table,
        })

    context = {'tables': tables, 'relationships': relationships_list}
    return render(request, 'relationships.html', context)


# ─────────────────────────────────────────────────────────────────────────────
# Query Builder views
# ─────────────────────────────────────────────────────────────────────────────

import json
import decimal
import datetime
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt, ensure_csrf_cookie
from django.apps import apps
from django.db import models as django_models
from django.shortcuts import get_object_or_404

APP_LABEL = 'main'   # <-- change to your app name if different


@ensure_csrf_cookie
def query_builder(request):
    """Renders the query builder page."""
    return render(request, 'query_builder.html')


def query_api(request):
    """
    GET /query-api/?table=Client&fields=id&fields=nume&fields=email
    Returns rows as JSON. Supports optional filters.
    """
    table_name   = request.GET.get('table', '').strip()
    fields       = request.GET.getlist('fields')
    filter_field = request.GET.get('filter_field', '').strip()
    filter_op    = request.GET.get('filter_op', 'icontains').strip()
    filter_value = request.GET.get('filter_value', '').strip()
    order_by     = request.GET.get('order_by', '').strip()
    limit        = int(request.GET.get('limit', 200))

    if not table_name:
        return JsonResponse({'error': 'table parameter is required'}, status=400)

    try:
        Model = apps.get_model(APP_LABEL, table_name)
    except LookupError:
        return JsonResponse({'error': f'Table "{table_name}" not found in app "{APP_LABEL}"'}, status=404)

    valid_fields = {f.name for f in Model._meta.get_fields() if hasattr(f, 'name')}
    requested = [f for f in fields if f in valid_fields] if fields else list(valid_fields)
    if not requested:
        return JsonResponse({'error': 'No valid fields requested'}, status=400)

    qs = Model.objects.all()

    if filter_field and filter_value and filter_field in valid_fields:
        allowed_ops = {
            'icontains', 'contains', 'exact', 'iexact',
            'startswith', 'endswith', 'gt', 'gte', 'lt', 'lte'
        }
        if filter_op in allowed_ops:
            lookup = {f'{filter_field}__{filter_op}': filter_value}
            qs = qs.filter(**lookup)

    if order_by and order_by.lstrip('-') in valid_fields:
        qs = qs.order_by(order_by)

    total = qs.count()
    rows = list(qs.values(*requested)[:limit])

    def serialize(v):
        if isinstance(v, decimal.Decimal):
            return float(v)
        if isinstance(v, (datetime.date, datetime.datetime)):
            return v.isoformat()
        return v

    rows = [{k: serialize(v) for k, v in row.items()} for row in rows]

    return JsonResponse({'table': table_name, 'fields': requested, 'total': total, 'rows': rows})


def schema_api(request):
    """
    GET /schema-api/
    Returns the full schema (tables + fields) for the app.
    """
    app_models = apps.get_app_config(APP_LABEL).get_models()
    tables = []
    FK_TYPES = (django_models.ForeignKey, django_models.OneToOneField, django_models.ManyToManyField)

    for model in app_models:
        fields_data = []
        for field in model._meta.get_fields():
            if field.is_relation and field.auto_created and not field.concrete:
                continue
            if not hasattr(field, 'name'):
                continue
            fields_data.append({
                'name':   field.name,
                'type':   type(field).__name__,
                'is_pk':  getattr(field, 'primary_key', False),
                'is_fk':  isinstance(field, FK_TYPES),
            })
        tables.append({
            'name':     model.__name__,
            'db_table': model._meta.db_table,
            'fields':   fields_data,
        })

    return JsonResponse({'tables': tables})


# ─────────────────────────────────────────────────────────────────────────────
# Saved Queries API  (NEW)
# ─────────────────────────────────────────────────────────────────────────────

from .models import SavedQuery   # <-- new model (see models.py additions below)
from django.views.decorators.http import require_http_methods


@csrf_exempt
@require_http_methods(["GET", "POST"])
def saved_queries_api(request):
    """
    GET  /saved-queries/        → list all saved queries
    POST /saved-queries/        → save a new query (JSON body)
    """
    if request.method == 'GET':
        queries = SavedQuery.objects.order_by('-created_at').values(
            'id', 'name', 'table_name', 'fields', 'filter_field',
            'filter_op', 'filter_value', 'order_by', 'row_limit', 'created_at'
        )
        result = []
        for q in queries:
            q['created_at'] = q['created_at'].isoformat()
            result.append(q)
        return JsonResponse({'queries': result})

    elif request.method == 'POST':
        try:
            data = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON'}, status=400)

        name = data.get('name', '').strip()
        if not name:
            return JsonResponse({'error': 'name is required'}, status=400)

        sq = SavedQuery.objects.create(
            name=name,
            table_name=data.get('table_name', ''),
            fields=json.dumps(data.get('fields', [])),
            filter_field=data.get('filter_field', ''),
            filter_op=data.get('filter_op', 'icontains'),
            filter_value=data.get('filter_value', ''),
            order_by=data.get('order_by', ''),
            row_limit=int(data.get('row_limit', 200)),
        )
        return JsonResponse({
            'id': sq.id,
            'name': sq.name,
            'created_at': sq.created_at.isoformat(),
        }, status=201)

    return JsonResponse({'error': 'Method not allowed'}, status=405)


@csrf_exempt
def saved_query_detail_api(request, pk):
    """
    GET    /saved-queries/<pk>/  → retrieve one saved query
    DELETE /saved-queries/<pk>/  → delete a saved query
    """
    sq = get_object_or_404(SavedQuery, pk=pk)

    if request.method == 'GET':
        return JsonResponse({
            'id': sq.id,
            'name': sq.name,
            'table_name': sq.table_name,
            'fields': json.loads(sq.fields),
            'filter_field': sq.filter_field,
            'filter_op': sq.filter_op,
            'filter_value': sq.filter_value,
            'order_by': sq.order_by,
            'row_limit': sq.row_limit,
            'created_at': sq.created_at.isoformat(),
        })

    elif request.method == 'DELETE':
        sq.delete()
        return JsonResponse({'deleted': True})

    return JsonResponse({'error': 'Method not allowed'}, status=405)