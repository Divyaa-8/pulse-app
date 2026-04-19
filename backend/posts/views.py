from rest_framework import generics, status, permissions
from rest_framework.views import APIView
from rest_framework.response import Response

from .models import Post, Comment, Like
from .serializers import PostSerializer, PostCreateSerializer, CommentSerializer


class FeedView(generics.ListAPIView):
    """
    GET /api/posts/           — all posts (public)
    GET /api/posts/?author=   — posts by a specific user
    GET /api/posts/?feed=true — posts from followed users (auth required)
    """
    serializer_class = PostSerializer

    def get_permissions(self):
        if self.request.query_params.get('feed') == 'true':
            return [permissions.IsAuthenticated()]
        return [permissions.AllowAny()]

    def get_queryset(self):
        qs = Post.objects.select_related('author').prefetch_related('comments__author', 'likes')

        author = self.request.query_params.get('author')
        if author:
            return qs.filter(author__username=author)

        if self.request.query_params.get('feed') == 'true':
            following_ids = self.request.user.following.values_list('followee_id', flat=True)
            return qs.filter(author_id__in=following_ids)

        return qs

    def get_serializer_context(self):
        return {'request': self.request}


class PostCreateView(generics.CreateAPIView):
    """POST /api/posts/create/  — create a new post."""
    serializer_class = PostCreateSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        post = serializer.save(author=self.request.user)
        return post

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        post = serializer.save(author=request.user)
        return Response(
            PostSerializer(post, context={'request': request}).data,
            status=status.HTTP_201_CREATED
        )


class PostDetailView(APIView):
    """
    GET    /api/posts/<id>/  — view a post
    PATCH  /api/posts/<id>/  — edit (author only)
    DELETE /api/posts/<id>/  — delete (author only)
    """
    def get_permissions(self):
        if self.request.method == 'GET':
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated()]

    def get_post(self, pk):
        try:
            return Post.objects.get(pk=pk)
        except Post.DoesNotExist:
            return None

    def get(self, request, pk):
        post = self.get_post(pk)
        if not post:
            return Response({'error': 'Post not found.'}, status=404)
        return Response(PostSerializer(post, context={'request': request}).data)

    def patch(self, request, pk):
        post = self.get_post(pk)
        if not post:
            return Response({'error': 'Post not found.'}, status=404)
        if post.author != request.user:
            return Response({'error': 'Not your post.'}, status=403)
        serializer = PostCreateSerializer(post, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(PostSerializer(post, context={'request': request}).data)
        return Response(serializer.errors, status=400)

    def delete(self, request, pk):
        post = self.get_post(pk)
        if not post:
            return Response({'error': 'Post not found.'}, status=404)
        if post.author != request.user:
            return Response({'error': 'Not your post.'}, status=403)
        post.delete()
        return Response({'message': 'Post deleted.'}, status=204)


class LikeView(APIView):
    """
    POST   /api/posts/<id>/like/  — like
    DELETE /api/posts/<id>/like/  — unlike
    """

    def post(self, request, pk):
        try:
            post = Post.objects.get(pk=pk)
        except Post.DoesNotExist:
            return Response({'error': 'Post not found.'}, status=404)

        like, created = Like.objects.get_or_create(post=post, user=request.user)
        if not created:
            return Response({'message': 'Already liked.'})
        return Response({'message': 'Liked!', 'likes_count': post.likes_count})

    def delete(self, request, pk):
        try:
            post = Post.objects.get(pk=pk)
        except Post.DoesNotExist:
            return Response({'error': 'Post not found.'}, status=404)

        Like.objects.filter(post=post, user=request.user).delete()
        return Response({'message': 'Unliked.', 'likes_count': post.likes_count})


class CommentListCreateView(APIView):
    """
    GET  /api/posts/<id>/comments/  — list comments
    POST /api/posts/<id>/comments/  — add a comment
    """

    def get_permissions(self):
        if self.request.method == 'GET':
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated()]

    def get(self, request, pk):
        try:
            post = Post.objects.get(pk=pk)
        except Post.DoesNotExist:
            return Response({'error': 'Post not found.'}, status=404)
        comments = post.comments.select_related('author').all()
        return Response(CommentSerializer(comments, many=True).data)

    def post(self, request, pk):
        try:
            post = Post.objects.get(pk=pk)
        except Post.DoesNotExist:
            return Response({'error': 'Post not found.'}, status=404)
        serializer = CommentSerializer(data=request.data)
        if serializer.is_valid():
            comment = serializer.save(post=post, author=request.user)
            return Response(
                CommentSerializer(comment).data,
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=400)


class CommentDeleteView(APIView):
    """DELETE /api/posts/comments/<id>/  — delete your comment."""

    def delete(self, request, pk):
        try:
            comment = Comment.objects.get(pk=pk)
        except Comment.DoesNotExist:
            return Response({'error': 'Comment not found.'}, status=404)
        if comment.author != request.user:
            return Response({'error': 'Not your comment.'}, status=403)
        comment.delete()
        return Response({'message': 'Comment deleted.'}, status=204)


# ── Direct Messages ──────────────────────────────────────────────────────
from .models import DirectMessage
from django.contrib.auth import get_user_model
from django.db.models import Q, Max

UserModel = get_user_model()


class DMConversationListView(APIView):
    """GET /api/posts/dm/conversations/  — list all people you've DM'd."""

    def get(self, request):
        me = request.user
        # Get all users who have exchanged messages with me
        sent_to = DirectMessage.objects.filter(sender=me).values_list('recipient_id', flat=True)
        received_from = DirectMessage.objects.filter(recipient=me).values_list('sender_id', flat=True)
        user_ids = set(list(sent_to) + list(received_from))

        conversations = []
        for uid in user_ids:
            other = UserModel.objects.get(pk=uid)
            last_msg = DirectMessage.objects.filter(
                Q(sender=me, recipient=other) | Q(sender=other, recipient=me)
            ).last()
            unread = DirectMessage.objects.filter(sender=other, recipient=me, read=False).count()
            conversations.append({
                'user': {
                    'id': other.id,
                    'username': other.username,
                    'avatar': request.build_absolute_uri(other.avatar.url) if other.avatar else None,
                },
                'last_message': last_msg.body if last_msg else '',
                'last_time': last_msg.created_at.isoformat() if last_msg else '',
                'unread_count': unread,
            })

        conversations.sort(key=lambda x: x['last_time'], reverse=True)
        return Response(conversations)


class DMMessagesView(APIView):
    """
    GET  /api/posts/dm/<username>/  — get messages with a user
    POST /api/posts/dm/<username>/  — send a message
    """

    def get(self, request, username):
        try:
            other = UserModel.objects.get(username=username)
        except UserModel.DoesNotExist:
            return Response({'error': 'User not found'}, status=404)

        messages = DirectMessage.objects.filter(
            Q(sender=request.user, recipient=other) |
            Q(sender=other, recipient=request.user)
        ).order_by('created_at')

        # Mark received as read
        messages.filter(recipient=request.user, read=False).update(read=True)

        data = [{
            'id': m.id,
            'sender': m.sender.username,
            'body': m.body,
            'created_at': m.created_at.isoformat(),
            'read': m.read,
            'is_mine': m.sender == request.user,
        } for m in messages]
        return Response(data)

    def post(self, request, username):
        try:
            other = UserModel.objects.get(username=username)
        except UserModel.DoesNotExist:
            return Response({'error': 'User not found'}, status=404)

        body = request.data.get('body', '').strip()
        if not body:
            return Response({'error': 'Message cannot be empty'}, status=400)

        msg = DirectMessage.objects.create(
            sender=request.user, recipient=other, body=body
        )
        return Response({
            'id': msg.id,
            'sender': msg.sender.username,
            'body': msg.body,
            'created_at': msg.created_at.isoformat(),
            'is_mine': True,
        }, status=201)
