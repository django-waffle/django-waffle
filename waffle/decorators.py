from __future__ import annotations

from collections.abc import Callable
from functools import wraps, WRAPPER_ASSIGNMENTS
from typing import Any, TypeVar

from django.http import Http404, HttpRequest, HttpResponse, HttpResponsePermanentRedirect, HttpResponseRedirect
from django.http.response import HttpResponseBase
from django.shortcuts import redirect
from django.urls import reverse, NoReverseMatch

from waffle import flag_is_active, switch_is_active

_ViewT = TypeVar("_ViewT", bound=Callable[..., HttpResponseBase])


def waffle_flag(
    flag_name: str, redirect_to: Callable | str | None = None,
    *, forward_args: bool = True,
) -> Callable[[_ViewT], _ViewT]:
    def decorator(view: _ViewT) -> _ViewT:
        @wraps(view, assigned=WRAPPER_ASSIGNMENTS)
        def _wrapped_view(request, *args, **kwargs):
            if flag_name.startswith('!'):
                active = not flag_is_active(request, flag_name[1:])
            else:
                active = flag_is_active(request, flag_name)

            if not active:
                if forward_args:
                    response_to_redirect_to = get_response_to_redirect(redirect_to, *args, **kwargs)
                else:
                    response_to_redirect_to = get_response_to_redirect(redirect_to)
                if response_to_redirect_to:
                    return response_to_redirect_to
                else:
                    raise Http404

            return view(request, *args, **kwargs)
        return _wrapped_view  # type: ignore[return-value]
    return decorator


def waffle_switch(
    switch_name: str, redirect_to: Callable | str | None = None,
    *, forward_args: bool = True,
) -> Callable[[_ViewT], _ViewT]:
    def decorator(view: _ViewT) -> _ViewT:
        @wraps(view, assigned=WRAPPER_ASSIGNMENTS)
        def _wrapped_view(request, *args, **kwargs):
            if switch_name.startswith('!'):
                active = not switch_is_active(switch_name[1:])
            else:
                active = switch_is_active(switch_name)

            if not active:
                if forward_args:
                    response_to_redirect_to = get_response_to_redirect(redirect_to, *args, **kwargs)
                else:
                    response_to_redirect_to = get_response_to_redirect(redirect_to)
                if response_to_redirect_to:
                    return response_to_redirect_to
                else:
                    raise Http404

            return view(request, *args, **kwargs)
        return _wrapped_view  # type: ignore[return-value]
    return decorator


def get_response_to_redirect(
    view: Callable | str | None, *args: Any, **kwargs: Any,
) -> HttpResponseRedirect | HttpResponsePermanentRedirect | None:
    try:
        return redirect(reverse(view, args=args, kwargs=kwargs)) if view else None
    except NoReverseMatch:
        return None
