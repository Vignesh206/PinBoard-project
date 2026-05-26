from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from rest_framework import generics

from .forms import PostForm
from .models import Post
from .serializers import PostSerializer


def home_view(request):
    query = request.GET.get('q', '').strip()
    selected_category = request.GET.get('category', '').strip()
    posts = Post.objects.select_related('author').all()

    if selected_category:
        posts = posts.filter(category=selected_category)

    if query:
        posts = posts.filter(
            Q(title__icontains=query)
            | Q(description__icontains=query)
            | Q(author__username__icontains=query)
            | Q(category__icontains=query)
        )

    is_ajax = request.headers.get('x-requested-with') == 'XMLHttpRequest'
    paginator = Paginator(posts, 12)
    page_number = request.GET.get('page')

    try:
        page_obj = paginator.page(page_number or 1)
    except PageNotAnInteger:
        page_obj = paginator.page(1)
    except EmptyPage:
        if is_ajax:
            response = render(
                request,
                'posts/_post_cards.html',
                {'posts': [], 'query': query, 'selected_category': selected_category},
            )
            response['X-Has-Next'] = 'false'
            response['X-Next-Page'] = ''
            return response
        page_obj = paginator.page(paginator.num_pages)

    context = {
        'posts': page_obj.object_list,
        'page_obj': page_obj,
        'query': query,
        'categories': Post.CATEGORY_CHOICES,
        'selected_category': selected_category,
    }

    if is_ajax:
        response = render(request, 'posts/_post_cards.html', context)
        response['X-Has-Next'] = str(page_obj.has_next()).lower()
        response['X-Next-Page'] = str(page_obj.next_page_number()) if page_obj.has_next() else ''
        return response

    return render(request, 'posts/home.html', context)


def detail_view(request, pk):
    post = get_object_or_404(Post.objects.select_related('author'), pk=pk)
    return render(request, 'posts/detail.html', {'post': post})


@login_required
def create_post_view(request):
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            messages.success(request, 'Your post has been uploaded.')
            return redirect(post)
    else:
        form = PostForm()
    return render(request, 'posts/create.html', {'form': form})


def profile_view(request, username):
    profile_user = get_object_or_404(User, username=username)
    posts = Post.objects.filter(author=profile_user)
    return render(
        request,
        'posts/profile.html',
        {'profile_user': profile_user, 'posts': posts},
    )


@login_required
def like_post_view(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if request.user in post.likes.all():
        post.likes.remove(request.user)
    else:
        post.likes.add(request.user)
    return redirect(request.POST.get('next') or post)


@login_required
def save_post_view(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if request.user in post.saved_by.all():
        post.saved_by.remove(request.user)
    else:
        post.saved_by.add(request.user)
    return redirect(request.POST.get('next') or post)


class PostListAPIView(generics.ListAPIView):
    queryset = Post.objects.select_related('author').all()
    serializer_class = PostSerializer
