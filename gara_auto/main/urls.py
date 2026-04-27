from django.urls import path
from . import views


urlpatterns = [
    path('', views.home),
    path('relationships/', views.relationships, name='relationships'),
    path('query-builder/',  views.query_builder, name='query_builder'),
    path('query-api/',      views.query_api,     name='query_api'),
    path('schema-api/',     views.schema_api,    name='schema_api'),
    path('saved-queries/',            views.saved_queries_api,      name='saved_queries_api'),
    path('saved-queries/<int:pk>/',   views.saved_query_detail_api, name='saved_query_detail_api'),
]