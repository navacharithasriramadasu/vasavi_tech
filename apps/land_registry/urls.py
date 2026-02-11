"""
URL configuration for Land Registry app
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

app_name = 'land_registry'

urlpatterns = [
    # Land parcel endpoints
    path('parcels/', views.LandParcelListCreateView.as_view(), name='land-parcel-list'),
    path('parcels/<str:ulpid>/', views.LandParcelDetailView.as_view(), name='land-parcel-detail'),
    path('parcels/<str:ulpid>/summary/', views.land_parcel_summary, name='land-parcel-summary'),
    path('parcels/<str:ulpid>/verify/', views.verify_land_parcel, name='verify-land-parcel'),
    path('parcels/search/', views.LandParcelSearchView.as_view(), name='land-parcel-search'),
    path('my-parcels/', views.my_land_parcels, name='my-land-parcels'),
    
    # Ownership history
    path('parcels/<str:ulpid>/ownership-history/', views.LandOwnershipHistoryView.as_view(), name='ownership-history'),
    
    # Documents - Temporarily commented out as LandDocument model doesn't exist
    # path('parcels/<str:ulpid>/documents/', views.LandDocumentListCreateView.as_view(), name='land-documents'),
    
    # Encumbrances - Temporarily commented out as LandEncumbrance model doesn't exist
    # path('parcels/<str:ulpid>/encumbrances/', views.LandEncumbranceListCreateView.as_view(), name='land-encumbrances'),
    
    # Tax records
    path('parcels/<str:ulpid>/tax-records/', views.LandTaxRecordListCreateView.as_view(), name='land-tax-records'),
    
    # Survey numbers
    path('survey-numbers/village/<str:village_code>/', views.SurveyNumberListView.as_view(), name='survey-numbers'),
]
