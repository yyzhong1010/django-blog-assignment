from django import forms

from .models import BlogPost


class BlogPostForm(forms.ModelForm):
    """Form for user-editable fields; ownership comes from the request."""

    class Meta:
        model = BlogPost
        fields = ('title', 'text')
        labels = {'title': 'Title', 'text': 'Post'}
        widgets = {
            'title': forms.TextInput(
                attrs={'placeholder': 'Enter a clear post title'}
            ),
            'text': forms.Textarea(
                attrs={
                    'rows': 8,
                    'placeholder': 'Write the post text here...',
                }
            ),
        }
