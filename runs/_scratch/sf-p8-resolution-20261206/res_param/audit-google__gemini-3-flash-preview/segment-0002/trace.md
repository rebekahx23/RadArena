
## Call 1 - start

```json
{
  "event": "start",
  "call_number": 1,
  "timestamp_utc": "2026-12-06T09:26:07.351152+00:00",
  "context": {
    "role": "probe",
    "key": "res|png_body_media_resolution_ultra_high"
  },
  "model": "openrouter/google/gemini-3-flash-preview",
  "reserved_cost_usd": 0.004065,
  "reserve_policy": "prompt-bounded (text bytes + per-image allowance)",
  "reasoning_profile": null,
  "inputs": {
    "prompt": null,
    "messages": [
      {
        "role": "user",
        "content": [
          {
            "type": "image_url",
            "image_url": {
              "url": "[inline image omitted; sha256=8f63b680cabd8d26d9977f0404c354825f15addbcbd355cf81577ac5484f7499; chars=2672530]"
            }
          },
          {
            "type": "text",
            "text": "Reply {\"ok\": true} only."
          }
        ]
      }
    ],
    "kwargs": {}
  },
  "generation_settings": {
    "temperature": 0.0,
    "max_tokens": 64,
    "timeout": 120,
    "extra_body": {
      "provider": {
        "max_price": {
          "prompt": 0.5,
          "completion": 3.0,
          "image": 0.001,
          "request": 0
        }
      },
      "reasoning": {
        "effort": "minimal",
        "exclude": true
      },
      "media_resolution": "MEDIA_RESOLUTION_ULTRA_HIGH"
    }
  }
}
```

## Call 1 - end

```json
{
  "event": "end",
  "call_number": 1,
  "context": {
    "role": "probe",
    "key": "res|png_body_media_resolution_ultra_high"
  },
  "elapsed_seconds": 0.483,
  "outputs": null,
  "exception_type": "LMInvalidRequestError",
  "exception_message": "[google/gemini-3-flash-preview] litellm.BadRequestError: OpenrouterException - {\"error\":{\"message\":\"Invalid 'media_resolution' in request: [\\n  {\\n    \\\"code\\\": \\\"invalid_value\\\",\\n    \\\"values\\\": [\\n      \\\"MEDIA_RESOLUTION_UNSPECIFIED\\\",\\n      \\\"MEDIA_RESOLUTION_LOW\\\",\\n      \\\"MEDIA_RESOLUTION_MEDIUM\\\",\\n      \\\"MEDIA_RESOLUTION_HIGH\\\"\\n    ],\\n    \\\"path\\\": [],\\n    \\\"message\\\": \\\"Invalid option: expected one of \\\\\\\"MEDIA_RESOLUTION_UNSPECIFIED\\\\\\\"|\\\\\\\"MEDIA_RESOLUTION_LOW\\\\\\\"|\\\\\\\"MEDIA_RESOLUTION_MEDIUM\\\\\\\"|\\\\\\\"MEDIA_RESOLUTION_HIGH\\\\\\\"\\\"\\n  }\\n]\",\"code\":400,\"metadata\":{\"provider_name\":\"Google AI Studio\",\"previous_errors\":[{\"code\":400,\"message\":\"Invalid 'media_resolution' in request: [\\n  {\\n    \\\"code\\\": \\\"invalid_value\\\",\\n    \\\"values\\\": [\\n      \\\"MEDIA_RESOLUTION_UNSPECIFIED\\\",\\n      \\\"MEDIA_RESOLUTION_LOW\\\",\\n      \\\"MEDIA_RESOLUTION_MEDIUM\\\",\\n      \\\"MEDIA_RESOLUTION_HIGH\\\"\\n    ],\\n    \\\"path\\\": [],\\n    \\\"message\\\": \\\"Invalid option: expected one of \\\\\\\"MEDIA_RESOLUTION_UNSPECIFIED\\\\\\\"|\\\\\\\"MEDIA_RESOLUTION_LOW\\\\\\\"|\\\\\\\"MEDIA_RESOLUTION_MEDIUM\\\\\\\"|\\\\\\\"MEDIA_RESOLUTION_HIGH\\\\\\\"\\\"\\n  }\\n]\",\"provider_name\":\"Google\"}]}},\"user_id\":\"org_31cNwYwR0fqLllTQjaVlcX8181f\"}",
  "accounted_cost_usd": 0.004065,
  "cost_known": false,
  "reasoning": {
    "profile": null,
    "request": {
      "effort": "minimal",
      "exclude": true
    },
    "effort": "minimal",
    "status": "excluded_by_request",
    "tokens": null,
    "text_chars": 0,
    "detail_types": []
  },
  "history": []
}
```

## Call 2 - start

```json
{
  "event": "start",
  "call_number": 2,
  "timestamp_utc": "2026-12-06T09:26:07.874522+00:00",
  "context": {
    "role": "probe",
    "key": "res|png_body_media_resolution_ultra_high_lc"
  },
  "model": "openrouter/google/gemini-3-flash-preview",
  "reserved_cost_usd": 0.0040565,
  "reserve_policy": "prompt-bounded (text bytes + per-image allowance)",
  "reasoning_profile": null,
  "inputs": {
    "prompt": null,
    "messages": [
      {
        "role": "user",
        "content": [
          {
            "type": "image_url",
            "image_url": {
              "url": "[inline image omitted; sha256=8f63b680cabd8d26d9977f0404c354825f15addbcbd355cf81577ac5484f7499; chars=2672530]"
            }
          },
          {
            "type": "text",
            "text": "Reply {\"ok\": true} only."
          }
        ]
      }
    ],
    "kwargs": {}
  },
  "generation_settings": {
    "temperature": 0.0,
    "max_tokens": 64,
    "timeout": 120,
    "extra_body": {
      "provider": {
        "max_price": {
          "prompt": 0.5,
          "completion": 3.0,
          "image": 0.001,
          "request": 0
        }
      },
      "reasoning": {
        "effort": "minimal",
        "exclude": true
      },
      "media_resolution": "ultra_high"
    }
  }
}
```

## Call 2 - end

```json
{
  "event": "end",
  "call_number": 2,
  "context": {
    "role": "probe",
    "key": "res|png_body_media_resolution_ultra_high_lc"
  },
  "elapsed_seconds": 0.178,
  "outputs": null,
  "exception_type": "LMInvalidRequestError",
  "exception_message": "[google/gemini-3-flash-preview] litellm.BadRequestError: OpenrouterException - {\"error\":{\"message\":\"Invalid 'media_resolution' in request: [\\n  {\\n    \\\"code\\\": \\\"invalid_value\\\",\\n    \\\"values\\\": [\\n      \\\"MEDIA_RESOLUTION_UNSPECIFIED\\\",\\n      \\\"MEDIA_RESOLUTION_LOW\\\",\\n      \\\"MEDIA_RESOLUTION_MEDIUM\\\",\\n      \\\"MEDIA_RESOLUTION_HIGH\\\"\\n    ],\\n    \\\"path\\\": [],\\n    \\\"message\\\": \\\"Invalid option: expected one of \\\\\\\"MEDIA_RESOLUTION_UNSPECIFIED\\\\\\\"|\\\\\\\"MEDIA_RESOLUTION_LOW\\\\\\\"|\\\\\\\"MEDIA_RESOLUTION_MEDIUM\\\\\\\"|\\\\\\\"MEDIA_RESOLUTION_HIGH\\\\\\\"\\\"\\n  }\\n]\",\"code\":400,\"metadata\":{\"provider_name\":\"Google AI Studio\",\"previous_errors\":[{\"code\":400,\"message\":\"Invalid 'media_resolution' in request: [\\n  {\\n    \\\"code\\\": \\\"invalid_value\\\",\\n    \\\"values\\\": [\\n      \\\"MEDIA_RESOLUTION_UNSPECIFIED\\\",\\n      \\\"MEDIA_RESOLUTION_LOW\\\",\\n      \\\"MEDIA_RESOLUTION_MEDIUM\\\",\\n      \\\"MEDIA_RESOLUTION_HIGH\\\"\\n    ],\\n    \\\"path\\\": [],\\n    \\\"message\\\": \\\"Invalid option: expected one of \\\\\\\"MEDIA_RESOLUTION_UNSPECIFIED\\\\\\\"|\\\\\\\"MEDIA_RESOLUTION_LOW\\\\\\\"|\\\\\\\"MEDIA_RESOLUTION_MEDIUM\\\\\\\"|\\\\\\\"MEDIA_RESOLUTION_HIGH\\\\\\\"\\\"\\n  }\\n]\",\"provider_name\":\"Google\"}]}},\"user_id\":\"org_31cNwYwR0fqLllTQjaVlcX8181f\"}",
  "accounted_cost_usd": 0.0040565,
  "cost_known": false,
  "reasoning": {
    "profile": null,
    "request": {
      "effort": "minimal",
      "exclude": true
    },
    "effort": "minimal",
    "status": "excluded_by_request",
    "tokens": null,
    "text_chars": 0,
    "detail_types": []
  },
  "history": []
}
```

## Call 3 - start

```json
{
  "event": "start",
  "call_number": 3,
  "timestamp_utc": "2026-12-06T09:26:08.093344+00:00",
  "context": {
    "role": "probe",
    "key": "res|png_detail_original"
  },
  "model": "openrouter/google/gemini-3-flash-preview",
  "reserved_cost_usd": 0.0040505,
  "reserve_policy": "prompt-bounded (text bytes + per-image allowance)",
  "reasoning_profile": null,
  "inputs": {
    "prompt": null,
    "messages": [
      {
        "role": "user",
        "content": [
          {
            "type": "image_url",
            "image_url": {
              "url": "[inline image omitted; sha256=8f63b680cabd8d26d9977f0404c354825f15addbcbd355cf81577ac5484f7499; chars=2672530]",
              "detail": "original"
            }
          },
          {
            "type": "text",
            "text": "Reply {\"ok\": true} only."
          }
        ]
      }
    ],
    "kwargs": {}
  },
  "generation_settings": {
    "temperature": 0.0,
    "max_tokens": 64,
    "timeout": 120,
    "extra_body": {
      "provider": {
        "max_price": {
          "prompt": 0.5,
          "completion": 3.0,
          "image": 0.001,
          "request": 0
        }
      },
      "reasoning": {
        "effort": "minimal",
        "exclude": true
      }
    }
  }
}
```

## Call 3 - end

```json
{
  "event": "end",
  "call_number": 3,
  "context": {
    "role": "probe",
    "key": "res|png_detail_original"
  },
  "elapsed_seconds": 2.183,
  "outputs": [
    "{\"ok\": true}"
  ],
  "exception_type": null,
  "exception_message": null,
  "accounted_cost_usd": 0.001111,
  "cost_known": true,
  "reasoning": {
    "profile": null,
    "request": {
      "effort": "minimal",
      "exclude": true
    },
    "effort": "minimal",
    "status": "excluded_by_request",
    "tokens": 0,
    "text_chars": 0,
    "detail_types": [
      "reasoning.encrypted"
    ]
  },
  "history": [
    {
      "model": "openrouter/google/gemini-3-flash-preview",
      "response_model": "google/gemini-3-flash-preview",
      "usage": {
        "completion_tokens": 5,
        "prompt_tokens": 2192,
        "total_tokens": 2197,
        "completion_tokens_details": {
          "accepted_prediction_tokens": null,
          "audio_tokens": 0,
          "reasoning_tokens": 0,
          "rejected_prediction_tokens": null,
          "text_tokens": null,
          "image_tokens": 0,
          "video_tokens": null
        },
        "prompt_tokens_details": {
          "audio_tokens": 0,
          "cache_write_tokens": 0,
          "cached_tokens": 0,
          "image_tokens": null,
          "text_tokens": null,
          "video_tokens": 0,
          "initial_prompt_tokens": null,
          "cache_creation_tokens": 0
        },
        "cost": 0.001111,
        "is_byok": false,
        "cost_details": {
          "upstream_inference_cost": 0.001111,
          "upstream_inference_prompt_cost": 0.001096,
          "upstream_inference_completions_cost": 1.5e-05
        }
      },
      "cost": 0.001111,
      "outputs": [
        "{\"ok\": true}"
      ],
      "uuid": "6051faaf-ea0d-447a-98e2-08743418671a",
      "timestamp": "2026-12-06T01:26:10.275942"
    }
  ]
}
```

## Call 4 - start

```json
{
  "event": "start",
  "call_number": 4,
  "timestamp_utc": "2026-12-06T09:26:10.342378+00:00",
  "context": {
    "role": "probe",
    "key": "res|png_detail_xhigh"
  },
  "model": "openrouter/google/gemini-3-flash-preview",
  "reserved_cost_usd": 0.0040490000000000005,
  "reserve_policy": "prompt-bounded (text bytes + per-image allowance)",
  "reasoning_profile": null,
  "inputs": {
    "prompt": null,
    "messages": [
      {
        "role": "user",
        "content": [
          {
            "type": "image_url",
            "image_url": {
              "url": "[inline image omitted; sha256=8f63b680cabd8d26d9977f0404c354825f15addbcbd355cf81577ac5484f7499; chars=2672530]",
              "detail": "xhigh"
            }
          },
          {
            "type": "text",
            "text": "Reply {\"ok\": true} only."
          }
        ]
      }
    ],
    "kwargs": {}
  },
  "generation_settings": {
    "temperature": 0.0,
    "max_tokens": 64,
    "timeout": 120,
    "extra_body": {
      "provider": {
        "max_price": {
          "prompt": 0.5,
          "completion": 3.0,
          "image": 0.001,
          "request": 0
        }
      },
      "reasoning": {
        "effort": "minimal",
        "exclude": true
      }
    }
  }
}
```

## Call 4 - end

```json
{
  "event": "end",
  "call_number": 4,
  "context": {
    "role": "probe",
    "key": "res|png_detail_xhigh"
  },
  "elapsed_seconds": 1.669,
  "outputs": [
    "{\"ok\": true}"
  ],
  "exception_type": null,
  "exception_message": null,
  "accounted_cost_usd": 0.000559,
  "cost_known": true,
  "reasoning": {
    "profile": null,
    "request": {
      "effort": "minimal",
      "exclude": true
    },
    "effort": "minimal",
    "status": "excluded_by_request",
    "tokens": 0,
    "text_chars": 0,
    "detail_types": [
      "reasoning.encrypted"
    ]
  },
  "history": [
    {
      "model": "openrouter/google/gemini-3-flash-preview",
      "response_model": "google/gemini-3-flash-preview",
      "usage": {
        "completion_tokens": 5,
        "prompt_tokens": 1088,
        "total_tokens": 1093,
        "completion_tokens_details": {
          "accepted_prediction_tokens": null,
          "audio_tokens": 0,
          "reasoning_tokens": 0,
          "rejected_prediction_tokens": null,
          "text_tokens": null,
          "image_tokens": 0,
          "video_tokens": null
        },
        "prompt_tokens_details": {
          "audio_tokens": 0,
          "cache_write_tokens": 0,
          "cached_tokens": 0,
          "image_tokens": null,
          "text_tokens": null,
          "video_tokens": 0,
          "initial_prompt_tokens": null,
          "cache_creation_tokens": 0
        },
        "cost": 0.000559,
        "is_byok": false,
        "cost_details": {
          "upstream_inference_cost": 0.000559,
          "upstream_inference_prompt_cost": 0.000544,
          "upstream_inference_completions_cost": 1.5e-05
        }
      },
      "cost": 0.000559,
      "outputs": [
        "{\"ok\": true}"
      ],
      "uuid": "b42f431d-9e53-4fe9-a041-156cfecaddcf",
      "timestamp": "2026-12-06T01:26:12.004404"
    }
  ]
}
```

## Call 5 - start

```json
{
  "event": "start",
  "call_number": 5,
  "timestamp_utc": "2026-12-06T09:26:12.053958+00:00",
  "context": {
    "role": "probe",
    "key": "res|png_detail_auto"
  },
  "model": "openrouter/google/gemini-3-flash-preview",
  "reserved_cost_usd": 0.0040485,
  "reserve_policy": "prompt-bounded (text bytes + per-image allowance)",
  "reasoning_profile": null,
  "inputs": {
    "prompt": null,
    "messages": [
      {
        "role": "user",
        "content": [
          {
            "type": "image_url",
            "image_url": {
              "url": "[inline image omitted; sha256=8f63b680cabd8d26d9977f0404c354825f15addbcbd355cf81577ac5484f7499; chars=2672530]",
              "detail": "auto"
            }
          },
          {
            "type": "text",
            "text": "Reply {\"ok\": true} only."
          }
        ]
      }
    ],
    "kwargs": {}
  },
  "generation_settings": {
    "temperature": 0.0,
    "max_tokens": 64,
    "timeout": 120,
    "extra_body": {
      "provider": {
        "max_price": {
          "prompt": 0.5,
          "completion": 3.0,
          "image": 0.001,
          "request": 0
        }
      },
      "reasoning": {
        "effort": "minimal",
        "exclude": true
      }
    }
  }
}
```

## Call 5 - end

```json
{
  "event": "end",
  "call_number": 5,
  "context": {
    "role": "probe",
    "key": "res|png_detail_auto"
  },
  "elapsed_seconds": 1.712,
  "outputs": [
    "{\"ok\": true}"
  ],
  "exception_type": null,
  "exception_message": null,
  "accounted_cost_usd": 0.000559,
  "cost_known": true,
  "reasoning": {
    "profile": null,
    "request": {
      "effort": "minimal",
      "exclude": true
    },
    "effort": "minimal",
    "status": "excluded_by_request",
    "tokens": 0,
    "text_chars": 0,
    "detail_types": [
      "reasoning.encrypted"
    ]
  },
  "history": [
    {
      "model": "openrouter/google/gemini-3-flash-preview",
      "response_model": "google/gemini-3-flash-preview",
      "usage": {
        "completion_tokens": 5,
        "prompt_tokens": 1088,
        "total_tokens": 1093,
        "completion_tokens_details": {
          "accepted_prediction_tokens": null,
          "audio_tokens": 0,
          "reasoning_tokens": 0,
          "rejected_prediction_tokens": null,
          "text_tokens": null,
          "image_tokens": 0,
          "video_tokens": null
        },
        "prompt_tokens_details": {
          "audio_tokens": 0,
          "cache_write_tokens": 0,
          "cached_tokens": 0,
          "image_tokens": null,
          "text_tokens": null,
          "video_tokens": 0,
          "initial_prompt_tokens": null,
          "cache_creation_tokens": 0
        },
        "cost": 0.000559,
        "is_byok": false,
        "cost_details": {
          "upstream_inference_cost": 0.000559,
          "upstream_inference_prompt_cost": 0.000544,
          "upstream_inference_completions_cost": 1.5e-05
        }
      },
      "cost": 0.000559,
      "outputs": [
        "{\"ok\": true}"
      ],
      "uuid": "7a60822d-0b16-42b2-bdb6-5b7bc4cebf0a",
      "timestamp": "2026-12-06T01:26:13.759616"
    }
  ]
}
```

## Call 6 - start

```json
{
  "event": "start",
  "call_number": 6,
  "timestamp_utc": "2026-12-06T09:26:13.806009+00:00",
  "context": {
    "role": "probe",
    "key": "res|png_part_media_resolution_ultra"
  },
  "model": "openrouter/google/gemini-3-flash-preview",
  "reserved_cost_usd": 0.0040704999999999995,
  "reserve_policy": "prompt-bounded (text bytes + per-image allowance)",
  "reasoning_profile": null,
  "inputs": {
    "prompt": null,
    "messages": [
      {
        "role": "user",
        "content": [
          {
            "type": "image_url",
            "image_url": {
              "url": "[inline image omitted; sha256=8f63b680cabd8d26d9977f0404c354825f15addbcbd355cf81577ac5484f7499; chars=2672530]"
            },
            "media_resolution": {
              "level": "media_resolution_ultra_high"
            }
          },
          {
            "type": "text",
            "text": "Reply {\"ok\": true} only."
          }
        ]
      }
    ],
    "kwargs": {}
  },
  "generation_settings": {
    "temperature": 0.0,
    "max_tokens": 64,
    "timeout": 120,
    "extra_body": {
      "provider": {
        "max_price": {
          "prompt": 0.5,
          "completion": 3.0,
          "image": 0.001,
          "request": 0
        }
      },
      "reasoning": {
        "effort": "minimal",
        "exclude": true
      }
    }
  }
}
```

## Call 6 - end

```json
{
  "event": "end",
  "call_number": 6,
  "context": {
    "role": "probe",
    "key": "res|png_part_media_resolution_ultra"
  },
  "elapsed_seconds": 1.507,
  "outputs": [
    "{\"ok\": true}"
  ],
  "exception_type": null,
  "exception_message": null,
  "accounted_cost_usd": 0.000559,
  "cost_known": true,
  "reasoning": {
    "profile": null,
    "request": {
      "effort": "minimal",
      "exclude": true
    },
    "effort": "minimal",
    "status": "excluded_by_request",
    "tokens": 0,
    "text_chars": 0,
    "detail_types": [
      "reasoning.encrypted"
    ]
  },
  "history": [
    {
      "model": "openrouter/google/gemini-3-flash-preview",
      "response_model": "google/gemini-3-flash-preview",
      "usage": {
        "completion_tokens": 5,
        "prompt_tokens": 1088,
        "total_tokens": 1093,
        "completion_tokens_details": {
          "accepted_prediction_tokens": null,
          "audio_tokens": 0,
          "reasoning_tokens": 0,
          "rejected_prediction_tokens": null,
          "text_tokens": null,
          "image_tokens": 0,
          "video_tokens": null
        },
        "prompt_tokens_details": {
          "audio_tokens": 0,
          "cache_write_tokens": 0,
          "cached_tokens": 0,
          "image_tokens": null,
          "text_tokens": null,
          "video_tokens": 0,
          "initial_prompt_tokens": null,
          "cache_creation_tokens": 0
        },
        "cost": 0.000559,
        "is_byok": false,
        "cost_details": {
          "upstream_inference_cost": 0.000559,
          "upstream_inference_prompt_cost": 0.000544,
          "upstream_inference_completions_cost": 1.5e-05
        }
      },
      "cost": 0.000559,
      "outputs": [
        "{\"ok\": true}"
      ],
      "uuid": "064cdf2e-5e4a-40ec-82e0-d1348bc31410",
      "timestamp": "2026-12-06T01:26:15.306644"
    }
  ]
}
```
