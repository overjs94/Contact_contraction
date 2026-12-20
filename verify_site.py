"""Check the exact static publication without requiring a web server."""
import hashlib
import json
from pathlib import Path
import xml.etree.ElementTree as ET

root=Path(__file__).resolve().parent/'site'
meta=json.loads((root/'recording-provenance.json').read_text())
assert not meta['python_backend_included'] and not meta['live_optimization_available']
for name,expected in meta['files'].items():
    path=(root/name).resolve()
    assert path.is_relative_to(root.resolve()) and path.is_file(),name
    assert hashlib.sha256(path.read_bytes()).hexdigest()==expected,name
assert not list(root.rglob('*.py'))
assert not (root/'.git').exists()
framework = 'https://github.com/overjs94/scale-aware-contact-transfer/'
links = {
    'index.html': ['tree/main', 'blob/main/docs/README.md', 'blob/main/docs/paper-viewer-terminology.md', 'blob/main/docs/models.md'],
    'evaluation/index.html': ['blob/main/docs/evaluation-suite.md', 'blob/main/docs/solver-review.md',
                              'blob/main/docs/reports/README.md', 'blob/main/docs/validation/README.md'],
    'evaluation/gallery/index.html': ['blob/main/docs/local-cycles.md', 'blob/main/docs/open-solver-plan.md'],
    'evaluation/sequences/index.html': ['blob/main/docs/sequence-cito.md', 'blob/main/src/contact_transfer/implicit_ddp.py'],
    'evaluation/sequences/sequence.js': ['blob/main/docs/validation/sequence-cito/'],
}
for name, targets in links.items():
    text = (root/name).read_text()
    for target in targets:
        assert framework + target in text, (name, target)
for marker in ['id="library-categories"','id="scenario-category"','id="scenario-status"']:
    assert marker in (root/'index.html').read_text(),marker
index=json.loads((root/'data/index.json').read_text())
for model in index['models']:
    data=json.loads((root/'data'/(model['id']+'.json')).read_text())
    assert len(data['q'])==len(data['times']) and len(data['times'])>1
    specs=data.get('instances') or [{'manifest':'./models/'+model['id']+'/model.json'}]
    if model['id']=='dual_cito':continue
    for spec in specs:
        path=root/spec['manifest'].removeprefix('./')
        manifest=json.loads(path.read_text())
        urdf=path.parent/manifest['urdf']
        assert ET.parse(urdf).getroot().tag=='robot'
        if 'urdf_sha256' in manifest:
            assert hashlib.sha256(urdf.read_bytes()).hexdigest()==manifest['urdf_sha256']
record=json.loads((root/'data/three_franka.json').read_text())
assert len(record['instances'])==3 and record['dof']==23
assert record['report']['tracking_passed'] and record['report']['force_envelopes_passed']
assert record['report']['seal_retained_before_vent']
assembly=json.loads((root/'data/table_assembly.json').read_text())
assert assembly['dof']==25 and len(assembly['instances'])==5
assert len(assembly['keyframes'])==8 and assembly['times'][-1]==30
assert assembly['report']['execution_passed'] and assembly['report']['leg_released']
assert assembly['report']['assembly_seated'] and len(assembly['objects'])==2
assert .020<assembly['report']['insertion_depth_m']<.030
print(f'Validated {len(meta["files"])} static files and {len(index["models"])} recordings')
panel=json.loads((root/'data/panel_fixture.json').read_text())
r=panel['report']
assert panel['dof']==23 and len(panel['instances'])==5 and len(panel['objects'])==1
assert len(panel['keyframes'])==8 and panel['times'][-1]==30
assert r['execution_passed'] and r['all_tools_released'] and r['fixture_supported']
assert r['source']['source_contact_positions_optimized'] and r['source']['synthetic_input']
assert r['source']['source_rho_after']>r['source']['source_rho_before']
assert not r['network_inference_executed'] and not r['full_geometry_certified']
assert abs(r['jig_support_final_N']-19.62)<.15
assert panel['instances'][-1]['role']=='static_jig'
mobile=json.loads((root/'data/mobile_panel.json').read_text());r=mobile['report']
assert mobile['dof']==37 and mobile['nq']==51 and len(mobile['instances'])==4
assert mobile['times'][-1]==36 and len(mobile['keyframes'])==9
assert r['execution_passed'] and r['fixture_supported'] and r['all_tools_released']
assert 1.35<r['base_travel_m']<1.45 and abs(r['jig_support_final_N']-19.62)<.15
assert all(x['provably_outside_fixed_base'] for x in r['workspace_comparison'].values())
assert not r['mobile_base_pose_prescribed'] and not r['object_pose_prescribed']
assert (root/'models/rby1_mobile/LICENSE.rby1').exists() and (root/'models/rby1_mobile/NOTICE.rby1').exists()

for id in ['hinged_door','folding_panel','drawer']:
    d=json.loads((root/'data'/(id+'.json')).read_text());r=d['report']
    assert r['execution_passed'] and r['object_joint_actuators']==0 and not r['object_pose_prescribed']
    assert r['contact_fraction']>.95 and not r['unexpected_penetrations_m']
    assert d['articulated_object'] and len(d['instances'])==2 and len(d['keyframes'])==5
    assert len(d['q'][0])==d['nq'] and d['times'][-1]==14
for amp,passed in [(2,True),(8,True),(25,False)]:
    d=json.loads((root/'data'/f'mobile_push_{amp}.json').read_text());r=d['report']['robustness']
    assert r['recovery_passed'] and r['all_task_checks_passed']==passed
    assert d['external_disturbances'][0]['force_world_N']==[0,amp,0]

for id in ['free_box_lid','free_folding_object','free_portable_drawer']:
    d=json.loads((root/'data'/(id+'.json')).read_text());r=d['report']
    assert r['execution_passed'] and r['arm_count']==3 and not r['world_hinge']
    assert r['object_joint_actuators']==0 and r['contact_fraction']==[1.,1.,1.]
    assert len(d['instances'])==4 and d['instances'][-1]['floating_base']
    assert d['contact_contraction']['dense_sample_count']==125
    assert not r['full_paper_pipeline_executed'] and r['planning_mode']=='nominal_path_baseline'
force=json.loads((root/'data/free_box_push.json').read_text())
assert force['external_disturbances'][0]['force_world_N']==[0,5,0]
assert any(e['time']==8.5 and '화살표' in e['id'] for e in force['events'])

clamp=json.loads((root/'data/robotiq_2f85.json').read_text());r=clamp['report']
assert len(clamp['instances'])==2 and clamp['dof']==8 and r['passed']
assert r['native_internal_equalities']==3 and not r['object_pose_prescribed']
assert all(38<v<42 for v in r['mean_jaw_force_N'])
assert r['maximum_motor_force_Nm']<=5+1e-9 and not r['full_paper_pipeline_executed']
lift=json.loads((root/'data/panda_robotiq_lift.json').read_text());r=lift['report']
assert lift['dof']==29 and lift['nq']==36 and len(lift['instances'])==4
assert r['execution_passed'] and r['independent_plan']['passed']
assert r['sampled_interface_wrench_capability']['passed']
assert r['object_equality_constraints_used']==0 and r['internal_gripper_equalities']==3
assert r['reference_interpolation']=='holding_grasp' and not r['full_paper_pipeline_executed']
assert r['maximum_position_error_m']<.0003
assert min(r['maintained_contact_fraction'].values())>.9998
assert (root/'models/panda_robotiq_lift_edge_gripper/LICENSE.robotiq').exists()

for task in ['assembly','box','panel']:
    model_id='full_'+task
    if not any(m['id']==model_id for m in index['models']):continue
    d=json.loads((root/'data'/(model_id+'.json')).read_text());r=d['report'];s=r['selection']
    assert d['full_task_recording'] and d['multi_arm'] and r['execution_passed']
    assert r['full_variant_pipeline_executed'] and not r['full_paper_pipeline_executed']
    assert s['selection_executed'] and s['candidate_count']>=12
    assert s['keyframes']>=5 and s['intervals']==s['keyframes']-1
    assert r['sampled_interface_wrench_capability']['passed']
    assert not r['object_pose_prescribed'] and r['object_equality_constraints_used']==0
    assert d['contact_contraction']['dense_sample_count']==0 and not d['contact_contraction']['network_inference_executed']
    tool=d['provenance']['canonical_point_tool'];assert tool['radius_m']==.025
    assert [row[3] for row in tool['ee_to_tip'][:3]]==[0.,0.,.165]
    if task=='assembly':assert r['task_metrics']['leg_released'] and r['task_metrics']['lateral_error_m']<.002
print('Validated completed full-task records and explicit scope flags')

required_variants={'full','no_source_refinement','fixed_contact_types','fixed_path','no_arm_force_feedforward','contact_disabled','external_push'}
point_hashes=set();point_mounts=0
for task in ['assembly','box','panel']:
    data=json.loads((root/'data'/('full_'+task+'.json')).read_text())
    variants=data['report']['ablation_results']
    assert set(variants)==required_variants and not variants['contact_disabled']['execution_passed']
    pulse=json.loads((root/'data'/('full_'+task+'_external_push.json')).read_text())['external_disturbances']
    assert len(pulse)==1 and pulse[0]['force_world_N']==[5.,0.,0.] and pulse[0]['duration']==1.
for item in index['models']:
    if not item['id'].startswith('full_'):continue
    data=json.loads((root/'data'/(item['id']+'.json')).read_text())
    assert len(data['report']['ablation_results'])==7
    contacts=data['native_contact_samples']
    assert contacts['source']=='raw_native_contacts' and not contacts['interpolated']
    assert contacts['sample_times_s']==data['times'] and len(contacts['frames'])==len(data['times'])
    for instance in data['instances']:
        manifest=json.loads((root/instance['manifest'].removeprefix('./')).read_text())
        if 'point_tool' not in manifest:continue
        tool=manifest['point_tool'];assert tool['radius_m']==.025 and [r[3] for r in tool['ee_to_tip'][:3]]==[0.,0.,.165]
        point_hashes.add(tool['urdf_sha256']);point_mounts+=1
assert len(point_hashes)==1 and point_mounts==29
summary=json.loads((root/'reports/full-scenario-results.json').read_text())
assert all(case['full']['execution_passed'] and len(case['variants'])==7 for case in summary['cases'].values())
assert (root/'reports/full-scenario-flow.svg').is_file()
print('Validated 21 controlled trials and 29 identical spherical tool mounts')
box=json.loads((root/'data/full_box.json').read_text())
spec=next(i for i in box['instances'] if i['id']=='object')
manifest_path=root/spec['manifest'].removeprefix('./');manifest=json.loads(manifest_path.read_text())
body=ET.parse(manifest_path.parent/manifest['urdf']).find("link[@name='base']")
assert body.find("visual[@name='base_handle_connector']") is not None
assert body.find("collision[@name='base_handle_connector']") is not None
assert json.loads((root/'data/free_box_lid.json').read_text())['known_modeling_issues']
assert json.loads((root/'data/free_box_push.json').read_text())['known_modeling_issues']
for task,case in summary['cases'].items():
    record=json.loads((root/'data'/('full_'+task+'.json')).read_text())
    for key,value in case['native_identity'].items():assert record['provenance'][key]==value
print('Validated measured contact overlays, repaired box geometry, and historical-model warnings')
study=json.loads((root/'data/algorithm-comparisons.json').read_text())
trials=study['source_robustness']['trials'];assert len(trials)==14
assert study['source_robustness']['controller_settings_equal']
shared_hashes=set(point_hashes);extra_points=0
for trial in trials:
    d=json.loads((root/'data'/(trial['recording_id']+'.json')).read_text());r=d['report']
    assert d['comparison_recording'] and not d['full_task_recording']
    assert r['execution_passed']==trial['execution_passed'] and not r['object_pose_prescribed']
    assert r['object_equality_constraints_used']==0 and r['arm_force_selection']==[0.]*6
    assert r['source']['optimization_vertex_count']==(8 if trial['robustness_enabled'] else 1)
    assert d['native_contact_samples']['sample_times_s']==d['times']
for enabled in (True,False):
    group=[t for t in trials if t['robustness_enabled']==enabled]
    assert len({(t['native_case_id'],t['native_plan_id']) for t in group})==1
    assert next(t for t in group if t['force_N']==0)['execution_passed']
    assert next(t for t in group if t['force_N']==-4)['execution_passed']==enabled
for task in ('panel','box'):
    group=study['contact_types'][task];trial=group['counterfactuals'][0]
    assert trial['new_physical_trial_executed'] and not trial['execution_passed']
    assert trial['sequence_objective']>group['selected_sequence_objective']
assert study['contact_types']['assembly']['counterfactuals'][0]['stage']=='planning'
for item in index['models']:
    if not item['id'].startswith(('robust_refinement_','counterfactual_')):continue
    d=json.loads((root/'data'/(item['id']+'.json')).read_text())
    for spec in d['instances']:
        m=json.loads((root/spec['manifest'].removeprefix('./')).read_text());tool=m.get('point_tool')
        if tool:
            assert tool['radius_m']==.025 and [r[3] for r in tool['ee_to_tip'][:3]]==[0.,0.,.165]
            shared_hashes.add(tool['urdf_sha256']);extra_points+=1
assert len(shared_hashes)==1 and extra_points==47
assert (root/'data/source-robustness-comparison.svg').is_file()
assert (root/'data/type-counterfactual-comparison.svg').is_file()
print('Validated 14 matched robustness trials, 3 forced-type comparisons, and 76 shared spherical mounts')

# Current framework cohort; historical checks above remain unchanged.
current=json.loads((root/'data/research-study-summary.json').read_text())
assert current['new_native_trials_counted']==59
for task in ['panel','box','assembly']:
    d=json.loads((root/'data'/('research_full_'+task+'.json')).read_text());r=d['report']
    assert r['execution_passed'] and r['full_framework_pipeline_certified']
    assert not r['full_paper_pipeline_executed']
    assert all(s['source_certificate'] for s in r['selection']['source_certificates'])
    assert len(r['ablation_results'])==6 and d['summary']['physics_dt']==.001
    if task!='panel':assert d['contact_contraction']['source_model_extension'] and d['contact_contraction']['physical_source_site_count']==19
    for mode in ['on','off']:
        loaded=json.loads((root/'data'/f'research_loaded_{task}_{mode}.json').read_text())
        assert loaded['report']['execution_passed']
        assert loaded['report']['certified_full_disturbance']['inside_on_reference_certificate']['inside']
box=json.loads((root/'data/research_probe_box_on_opposite.json').read_text())
assert not box['report']['execution_passed'] and box['report']['robustness_probe']['inside_on_certificate']['inside']
paired=json.loads((root/'data/research-source-margin-comparison.json').read_text())
assert len(paired['trials'])==6
for mode,passed in [('on',True),('off',False)]:
    d=json.loads((root/'data'/f'research_source_margin_{mode}_slow_up4.json').read_text())
    assert d['report']['execution_passed']==passed
    assert d['external_disturbances'][0]['force_world_N']==[0.,0.,4.]
assert (root/'data/research-source-margin-response.svg').is_file()
print('Validated 59 current native trials, declared source extensions, and retained inside-margin counterexamples')

# Controller replays are separate from new source/target/CITO optimization.
controller=json.loads((root/'data/controller-study-summary.json').read_text())
assert len(controller['trials'])==9 and not controller['new_NLP_executed']
box_records=[]
for mode,passed in [('baseline',False),('preload',False),('allocation',True),('adaptive',True)]:
    d=json.loads((root/'data'/f'research_controller_box_{mode}_opposite.json').read_text())
    r=d['report'];assert r['execution_passed']==passed
    assert not r['controller_replay']['new_NLP_executed'] and not r['full_paper_pipeline_executed']
    assert all(j['limit_N']==40 for j in r['jaw_force'].values())
    box_records.append(d)
for field in ['plan_id','scene_sha256']:
    assert len({d['provenance'][field] for d in box_records})==1,field
assert all(d['external_disturbances']==box_records[0]['external_disturbances'] for d in box_records)
for task in ['panel','box','assembly']:
    d=json.loads((root/'data'/f'research_controller_{task}_adaptive_full.json').read_text());r=d['report']
    assert r['execution_passed'] and r['controller_replay']['all_solves_accepted']
    assert r['object_equality_constraints_used']==0 and not r['full_paper_pipeline_executed']
assert (root/'data/controller-allocation-response.svg').is_file()
print('Validated nine controller replays, matched physical loads, retained negative controls and accepted complete-task allocations')

# Link the offline Cycles stills to the exact deployed recording and time.
evaluation = root/'evaluation'
assert './evaluation/' in (root/'index.html').read_text()
evidence = json.loads((evaluation/'evidence.json').read_text())
assert len(evidence['timings']) == 6 and len(evidence['panel']) == 4
for task in ('panel','box','assembly'):
    name = f'research_full_{task}'
    recording = root/'data'/(name+'.json')
    run = json.loads(recording.read_text())
    frames = evidence['gallery'][task]
    assert len(frames) == 2 and frames[0]['sample'] < frames[1]['sample']
    for frame in frames:
        stem = evaluation/'stills'/frame['file']
        sidecar = json.loads(stem.with_suffix('.json').read_text())
        index = frame['sample']
        assert 0 <= index < len(run['times'])
        assert sidecar['recording_id'] == run['id'] == name
        assert sidecar['plan_id'] == run['provenance']['plan_id']
        assert sidecar['sample_index'] == index
        assert sidecar['time_s'] == frame['time'] == run['times'][index]
        assert sidecar['recording_sha256'] == hashlib.sha256(recording.read_bytes()).hexdigest()
        assert sidecar['sha256'] == hashlib.sha256(stem.with_suffix('.jpg').read_bytes()).hexdigest()
        assert 0 <= sidecar['max_link_origin_error_m'] <= 1e-5
for group in evidence['timings']:
    for profile in group['profiles'].values():
        if profile['wall_speedup'] is not None:
            assert profile['matched'] and profile['passed'] == group['rounds']
print('Verified six Cycles frames, solver comparisons and panel replay evidence')

four = evaluation/'four-stages'
assert './four-stages/' in (evaluation/'index.html').read_text()
study = json.loads((four/'report.json').read_text())
recording = root/'data/clamshell.json'
native = json.loads(recording.read_text())
report = native['report']
assert native['full_task_recording'] and native['multi_arm'] and report['execution_passed']
assert report['task_metrics']['floating_box'] and report['task_metrics']['passive_hinge']
assert not report['object_pose_prescribed'] and report['object_equality_constraints_used']==0
assert report['selection']['candidate_count']==24 and report['selection']['selected_types']==list('GPG')
assert len(native['native_contact_samples']['frames'])==len(native['times'])==601
assert len(study['frames'])==2 and study['box']['passed']==report['execution_passed']
for frame in study['frames']:
    sidecar=json.loads((four/(frame['file']+'.json')).read_text())
    assert sidecar['recording_sha256']==hashlib.sha256(recording.read_bytes()).hexdigest()
    assert sidecar['sha256']==hashlib.sha256((four/(frame['file']+'.jpg')).read_bytes()).hexdigest()
    assert native['times'][sidecar['sample_index']]==frame['time']==sidecar['time_s']
assert study['search']['matched'] and len(study['runs'])==5
assert all(r['count']==r['rejected']+r['pruned']+r['complete'] for r in study['runs'])
for group in study['solvers'].values():
    for result in group['profiles'].values():
        if not result['matched']:
            assert result['wall_speedup'] is None
print('Validated equal-depth box replay, motor-input ablation and solver comparisons')

sequences = evaluation/'sequences'
assert './evaluation/sequences/' in (root/'index.html').read_text()
assert 'sequence.js' in (sequences/'index.html').read_text()
for path in ('index.html','kim2022.bib'):
    assert '10.1109/IROS47612.2022.9981476' in (sequences/path).read_text()
trials = json.loads((sequences/'trials.json').read_text())
assert set(trials) == {'panel','box','assembly','mix','rby'}
for task, study in trials.items():
    modes = {'execution','admittance','material'} if task in {'mix','rby'} else {'execution'}
    runs = study['runs']
    assert len(runs) == 2*len(modes)
    assert {(r['solver'],r['mode']) for r in runs} == {(s,m) for s in ('ci-ddp','ipopt') for m in modes}
    for r in runs:
        path = sequences/'data'/(r['id']+'.json')
        assert hashlib.sha256(path.read_bytes()).hexdigest() == r['clip_sha256']
        clip = json.loads(path.read_text())
        assert clip['provenance']['plan_id'] == r['plan_id']
        assert len(clip['q']) == len(clip['times']) > 1
        assert len(clip['keyframes']) == 1+len(r['intervals'])
        for spec in clip['instances']:
            path = root/spec['manifest']
            model = json.loads(path.read_text())
            urdf = path.parent/model['urdf']
            assert ET.parse(urdf).getroot().tag == 'robot'
            if 'urdf_sha256' in model:
                assert hashlib.sha256(urdf.read_bytes()).hexdigest() == model['urdf_sha256']
        if r['id'] == study['poster']:
            frame = sequences/'stills'/(r['id']+'-'+str(study['posterIndex']))
            info = json.loads(frame.with_suffix('.json').read_text())
            assert info['execution_sha256'] == clip['provenance']['execution_sha256']
            assert info['recording_sha256'] == r['clip_sha256']
            assert clip['times'][info['sample_index']] == study['at']
            assert hashlib.sha256(frame.with_suffix('.jpg').read_bytes()).hexdigest() == info['sha256']
    assert study['poster'] in {r['id'] for r in runs}
for name, component in json.loads((sequences/'mesh/manifest.json').read_text()).items():
    assert hashlib.sha256((sequences/'mesh'/(name+'.bin')).read_bytes()).hexdigest() == component['sha256']
    assert all((root/'models'/p).is_file() for p in component['licenses'])
print('Validated 18 solver and controller trials, five Cycles stills and local URDF visuals')

cycles = root / 'cycles'
gallery = json.loads((cycles / 'index.json').read_text())
assert './evaluation/gallery/' in (root / 'index.html').read_text()
assert 'gallery.js' in (evaluation / 'gallery/index.html').read_text()
sources = {m['id']: root / 'data' / (m['id']+'.json')
           for m in json.loads((root / 'data/index.json').read_text())['models']}
sources.update({r['id']: sequences / 'data' / (r['id']+'.json')
                for study in trials.values() for r in study['runs']})
assert sorted(r['id'] for r in gallery) == sorted(sources)
for row in gallery:
    info = json.loads((cycles / (row['id']+'.json')).read_text())
    source = sources[row['id']]
    assert info['recording_id'] == row['id'] and info['engine'] == 'Blender Cycles'
    assert hashlib.sha256(source.read_bytes()).hexdigest() == info['recording_sha256']
    assert info['frames'][0]['time_s'] == row['time_s'] == json.loads(source.read_bytes())['times'][row['index']]
    assert sum(x[3]**2 for x in info['camera_world'][:3]) > 1e-4
    assert hashlib.sha256((cycles / row['file']).read_bytes()).hexdigest() == row['sha256'] == info['frames'][0]['sha256']
studio = json.loads((cycles / 'studio/studio.json').read_text())
for texture in [studio['environment'], *studio['maps'].values()]:
    assert hashlib.sha256((cycles / 'studio' / texture['file']).read_bytes()).hexdigest() == texture['sha256']
demo = json.loads((cycles / 'mix-demo/mix-trace.json').read_text())
assert demo['indices'] == demo['movie']['sample_indices'] and len(demo['frames']) == 17
for asset in [demo['movie'], *demo['frames']]:
    assert hashlib.sha256((cycles / 'mix-demo' / asset['file']).read_bytes()).hexdigest() == asset['sha256']
print('Validated Cycles gallery, studio and movie', len(gallery))
