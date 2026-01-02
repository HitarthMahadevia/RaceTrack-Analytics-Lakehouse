{% macro add_audit_columns() %}
    current_timestamp() as created_date,
    current_timestamp() as updated_date,
    'dbt' as created_by
{% endmacro %}
