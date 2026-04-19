from django.urls import path
from .views import (
    FeedView, PostCreateView, PostDetailView,
    LikeView, CommentListCreateView, CommentDeleteView
)

urlpatterns = [
    path('', FeedView.as_view()),                                   # GET
    path('create/', PostCreateView.as_view()),                      # POST
    path('<int:pk>/', PostDetailView.as_view()),                    # GET/PATCH/DELETE
    path('<int:pk>/like/', LikeView.as_view()),                     # POST/DELETE
    path('<int:pk>/comments/', CommentListCreateView.as_view()),    # GET/POST
    path('comments/<int:pk>/', CommentDeleteView.as_view()),        # DELETE
]

# DM endpoints
from .views import DMConversationListView, DMMessagesView
urlpatterns += [
    path('dm/conversations/', DMConversationListView.as_view()),
    path('dm/<str:username>/', DMMessagesView.as_view()),
]
