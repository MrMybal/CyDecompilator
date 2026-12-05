"""Stable names for the deferred catalogue; legacy registry/CLI names stay valid."""

def gateway_name(name):
    original=name.removeprefix('op_')
    if original.startswith('cy_'):category='runtime'
    elif original.startswith('native_debug_') or original in {'load_symbols','symbols_configure'}:category='debug'
    elif original.startswith('managed_'):category='patch'
    elif original.startswith('behavior_'):category='investigation'
    elif original.startswith(('workspace_', 'reconstruction_', 'investigation_', 'porting_', 'xbox_', 'unreal_', 'debug_', 'patch_', 'ai_', 'assistant_', 'remote_', 'update_', 'installation_')):
        category=original.split('_',1)[0]
    elif original in {'list_engines','list_components','install_component','remove_component','set_component_path'}:category='engines'
    elif original in {'list_backends','list_models'}:category='ai'
    else:category='project'
    return category+'.'+name
