terraform {
    required_providers {
        {%- for required_provider_name, required_provider_attributes in required_providers.items() %}
        {{ required_provider_name }} {
            {%- for required_provider_attribute, required_provider_value in required_provider_attributes.items() %}
            {{ required_provider_attribute }} = "{{ required_provider_value -}}"
            {%- endfor %}
        }
        {%- endfor %}
    }
}

{%- if local_providers is defined %}
    {% for local_provider_name, local_provider_attributes in local_providers.items() %}
provider "{{ local_provider_name }}" {
    {%- for local_provider_attribute, local_provider_value in local_provider_attributes.items() %}
    {{ local_provider_attribute }} = {{ local_provider_value | string | lower }}
    {%- endfor %}
}
    {%- endfor -%}
{%- endif -%}