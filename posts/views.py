from django.shortcuts import redirect, render, get_object_or_404
from django.contrib.auth.models import User
from django.views import View

from .forms import CommentForm, PostForm

from .models import Post

from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response

from .serializers import UserSerializer



def post_list(request):
    if request.method == 'POST' and request.user.is_authenticated:
        form = PostForm(request.POST, request.FILES)

        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            return redirect('posts:posts')
    else:
        form = PostForm()

    posts = Post.objects.select_related('author').order_by('-created_at')

    return render(request, 'posts/post_list.html', {
        'posts': posts,
        'form': form,
    })


class CommentsView(View):

    def get(self, request, post_id):
        post = get_object_or_404(Post, id=post_id)

        return render(request, 'posts/comments.html', {
            'post': post,
            'form': CommentForm(),
        })

    def post(self, request, post_id):
        post = get_object_or_404(Post, id=post_id)
        form = CommentForm(request.POST)

        if form.is_valid():
            comment = form.save(commit=False)
            comment.post = post
            comment.save()

            return redirect('posts:comments', post_id=post.id)

        return render(request, 'posts/comments.html', {
            'post': post,
            'form': form,
        })


@api_view(['GET', 'POST', 'PATCH', 'DELETE'])
def api_users(request, user_id=None):

    if user_id is None and request.method not in ['GET', 'POST']:
        return Response(
            {'detail': 'Метод не разрешён для списка пользователей'},
            status=status.HTTP_405_METHOD_NOT_ALLOWED
        )

    if user_id is not None and request.method not in ['GET', 'PATCH', 'DELETE']:
        return Response(
            {'detail': 'Метод не разрешён для отдельного пользователя'},
            status=status.HTTP_405_METHOD_NOT_ALLOWED
        )

    if request.method != 'GET' and not request.user.is_staff:
        return Response(
            {'detail': 'Менять пользователей может только сотрудник'},
            status=status.HTTP_403_FORBIDDEN
        )
    if user_id is None:
        if request.method == 'POST':
            serializer = UserSerializer(data=request.data)

            if serializer.is_valid():
                serializer.save()
                return Response(
                    serializer.data,
                    status=status.HTTP_201_CREATED
                )

            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )

        users = User.objects.filter(is_active=True).order_by('id')

        paginator = PageNumberPagination()
        page = paginator.paginate_queryset(users, request)

        serializer = UserSerializer(page, many=True)

        return paginator.get_paginated_response(serializer.data)


    user = get_object_or_404(User, id=user_id)

    if request.method == 'PATCH':
        serializer = UserSerializer(
            user,
            data=request.data,
            partial=True
        )

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    if request.method == 'DELETE':
        user.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    serializer = UserSerializer(user)
    return Response(serializer.data)