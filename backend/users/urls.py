from django.urls import path
from .views import (
    RegisterView, LoginView, LogoutView,
    ProfileView, MeView, FollowView, UserListView
)

urlpatterns = [
    path('', UserListView.as_view()),                         # GET /api/users/?search=
    path('register/', RegisterView.as_view()),                # POST
    path('login/', LoginView.as_view()),                      # POST
    path('logout/', LogoutView.as_view()),                    # POST
    path('me/', MeView.as_view()),                            # GET (auth required)
    path('profile/<str:username>/', ProfileView.as_view()),   # GET any, PATCH own
    path('<str:username>/follow/', FollowView.as_view()),     # POST / DELETE
]
