from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.models import User
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from .models import Post, Comment


def home(request):
    posts = Post.objects.all()
    return render(request, 'blog/home.html', {'posts': posts})


@login_required
def post_detail(request, post_id):
    post = get_object_or_404(Post, id=post_id)

    if request.method == 'POST':
        body = request.POST.get('body')

        if body:
            Comment.objects.create(
                post=post,
                author=request.user,
                body=body
            )

        return redirect('post_detail', post_id=post.id)

    return render(request, 'blog/post_detail.html', {'post': post})


def register(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        if User.objects.filter(username=username).exists():
            return render(request, 'blog/register.html', {
                'error': 'Username already exists. Please choose another one.'
            })

        user = User.objects.create_user(
            username=username,
            password=password
        )

        login(request, user)

        return redirect('home')

    return render(request, 'blog/register.html')


def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)
            return redirect('home')

        return render(request, 'blog/login.html', {
            'error': 'Invalid username or password.'
        })

    return render(request, 'blog/login.html')
def logout_view(request):
    logout(request)
    return redirect('home')

@login_required
def add_post(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        body = request.POST.get('body')
        image = request.FILES.get('image')

        if title and body:
            Post.objects.create(
                title=title,
                body=body,
                image=image,
                author=request.user
            )

            return redirect('home')

    return render(request, 'blog/add_post.html')


def delete_post(request, post_id):
    post = get_object_or_404(Post, id=post_id)

    if request.user == post.author:
        post.delete()

    return redirect('home')


def delete_comment(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id)
    post_id = comment.post.id

    if request.user == comment.author:
        comment.delete()

    return redirect('post_detail', post_id=post_id)