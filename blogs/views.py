from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import BlogPostForm
from .models import BlogPost


def home(request):
    """Show every post publicly, ordered from oldest to newest."""
    posts = BlogPost.objects.select_related('owner').order_by('date_added', 'id')
    return render(request, 'blogs/home.html', {'posts': posts})


def post_detail(request, pk):
    """Any visitor may read a post and its full text."""
    post = get_object_or_404(BlogPost.objects.select_related('owner'), pk=pk)
    return render(request, 'blogs/post_detail.html', {'post': post})


@login_required
def new_post(request):
    """Registered users can create posts; the view assigns ownership."""
    form = BlogPostForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        post = form.save(commit=False)
        post.owner = request.user
        post.save()
        return redirect('blogs:post_detail', pk=post.pk)
    return render(
        request,
        'blogs/post_form.html',
        {'form': form, 'page_title': 'Create a post'},
    )


@login_required
def edit_post(request, pk):
    """Only the owner can load or submit the edit form."""
    post = get_object_or_404(BlogPost, pk=pk, owner=request.user)
    form = BlogPostForm(request.POST or None, instance=post)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('blogs:post_detail', pk=post.pk)
    return render(
        request,
        'blogs/post_form.html',
        {'form': form, 'page_title': 'Edit post', 'post': post},
    )
