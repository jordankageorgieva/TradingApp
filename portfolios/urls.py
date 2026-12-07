from django.urls import path, include

from portfolios.views import PortfolioSummaryAPIView, PortfolioListAPIView, PortfolioDetailView, \
    PortfolioPerformanceView

urlpatterns =[
    # path(
    #     'summary/',
    #     PortfolioSummaryAPIView.as_view(),
    #     name='portfolio-summary'
    # ),
    # ====================
    path(
        '',
        PortfolioListAPIView.as_view(),
        name='portfolio-list'
    ),
    path(
        '<int:portfolio_id>/summary/',
        PortfolioSummaryAPIView.as_view(),
        name='portfolio-summary'
    ),
    path(
        '<int:pk>/',
        PortfolioDetailView.as_view(),
        name='portfolio-detail'
    ),
    path(
        '<int:pk>/performance/',
        PortfolioPerformanceView.as_view(),
        name='portfolio-performance'
    ),
    #=======================
    # path('api/portfolios/<int:portfolio_id>/', include([
    #     path(
    #         '',
    #         PortfolioDetailView.as_view(),
    #         name='portfolio-detail'
    #     ),
    #     path(
    #         'summary/',
    #         PortfolioSummaryAPIView.as_view(),
    #         name='portfolio-summary'
    #     ),
    # ])),
]