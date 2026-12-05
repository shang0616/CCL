"""Real Cargo fixtures for entry consistency; no language/performance claims."""
from pathlib import Path
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
import unittest
from unittest.mock import Mock,patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import entry_build as entry


class EntryBuildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.work=Path(os.environ.get('S6_TEST_WORK',entry.ROOT/'target'/('entry-tests-'+str(time.time_ns()))));cls.work.mkdir(parents=True,exist_ok=True)
        cls.logs=Path(os.environ.get('S6_TEST_LOGS',cls.work/'logs'));cls.logs.mkdir(parents=True,exist_ok=True)

    def fixture(self):
        root=self.work/(self._testMethodName+' space');root.mkdir();(root/'compiler').mkdir()
        previous=os.environ.get('CARGO_TARGET_DIR')
        os.environ['CARGO_TARGET_DIR']=str(root/'target')
        def restore_target():
            if previous is None:os.environ.pop('CARGO_TARGET_DIR',None)
            else:os.environ['CARGO_TARGET_DIR']=previous
        self.addCleanup(restore_target)
        (root/'Cargo.toml').write_text('[package]\nname="ccl"\nversion="0.0.1"\nedition="2024"\n[[bin]]\nname="ccl"\npath="compiler/main.rs"\n',encoding='utf-8')
        shutil.copyfile(entry.ROOT/'rust-toolchain.toml',root/'rust-toolchain.toml')
        self.edit(root,'one')
        logs=self.logs/self._testMethodName;logs.mkdir()
        process,record=entry.recorded_run(logs,'generate-lockfile',
            ['powershell.exe','-NoProfile','-File',entry.ROOT/'tools/cargo.ps1','generate-lockfile','--offline','--manifest-path',root/'Cargo.toml'],root,entry.build_env())
        self.assertIsNotNone(process);self.assertEqual(record['exit_code'],0)
        return root

    def edit(self,root,text):
        (root/'compiler/main.rs').write_text('fn main(){println!("'+text+'");}\n',encoding='utf-8')

    def capture_inputs(self,root,tag):
        dest=self.logs/self._testMethodName/'inputs'/tag;dest.mkdir(parents=True)
        for name in entry.BUILD_FILES+entry.BUILD_DIRS:
            path=root/name
            if path.is_file():shutil.copyfile(path,dest/name)
            elif path.is_dir():shutil.copytree(path,dest/name)

    def build(self,root,tag,starter=None):
        self.capture_inputs(root,tag)
        try:
            if starter is not None:
                receipt,_=entry.build_and_launch(root,tag,starter=starter)
            else:receipt=entry.prepare_build(root,tag)
            return receipt,json.loads(receipt.read_text('utf-8'))
        finally:
            folder=root/'target/entry-build'/tag
            if folder.exists():
                dest=self.logs/self._testMethodName/'attempts'/tag;dest.mkdir(parents=True)
                for path in folder.iterdir():
                    if path.is_file():shutil.copyfile(path,dest/path.name)

    def output(self,compiler):return subprocess.check_output([compiler]).decode().strip()

    def test_first_incremental_edit_and_pinned_window_version(self):
        root=self.fixture();first,a=self.build(root,'first')
        compiler,_=entry.validate_receipt(first,root)
        self.assertFalse(a['binary']['cargo_fresh']);self.assertEqual(self.output(compiler),'one')
        second,b=self.build(root,'incremental')
        self.assertTrue(b['binary']['cargo_fresh']);self.assertEqual(a['binary']['sha256'],b['binary']['sha256'])
        self.edit(root,'two');third,c=self.build(root,'edited')
        self.assertFalse(c['binary']['cargo_fresh']);self.assertNotEqual(a['binary']['sha256'],c['binary']['sha256'])
        self.assertNotEqual(a['source_after']['inventory_sha256'],c['source_after']['inventory_sha256'])
        self.assertEqual(self.output(entry.validate_receipt(third,root)[0]),'two')
        self.assertEqual(self.output(compiler),'one')  # Already-open window remains pinned.
        with self.assertRaises(entry.EntryError) as raised:entry.validate_receipt(first,root)
        self.assertEqual(raised.exception.code,'E_ENTRY_IDENTITY')

    def test_real_compile_failure_never_launches_existing_binary(self):
        root=self.fixture();_,old=self.build(root,'valid')
        artifact=Path(old['binary']['cargo_path']);old_hash=entry.sha(artifact)
        (root/'compiler/main.rs').write_bytes(b'fn main( { intentional Rust syntax error\n')
        launch=Mock()
        with self.assertRaises(entry.EntryError) as raised:self.build(root,'compile-failed',launch)
        self.assertEqual(raised.exception.code,'E_ENTRY_BUILD');launch.assert_not_called()
        failed=json.loads(raised.exception.receipt.read_text('utf-8'))
        self.assertEqual(failed['stage'],'cargo_build');self.assertEqual(failed['build']['exit_code'],101)
        self.assertEqual(failed['status'],'failed');self.assertNotIn('binary',failed)
        self.assertEqual(entry.sha(artifact),old_hash);self.assertFalse((raised.exception.receipt.parent/'launch.json').exists())
        with self.assertRaises(entry.EntryError):entry.validate_receipt(raised.exception.receipt,root)

    def test_locked_manifest_failure_keeps_old_binary_unlaunched(self):
        root=self.fixture();_,old=self.build(root,'valid')
        lock=(root/'Cargo.lock').read_bytes()
        path=root/'Cargo.toml';path.write_bytes(path.read_bytes().replace(b'0.0.1',b'0.0.2'))
        launch=Mock()
        with self.assertRaises(entry.EntryError) as raised:self.build(root,'lock-failed',launch)
        launch.assert_not_called();self.assertEqual(raised.exception.code,'E_ENTRY_BUILD')
        self.assertEqual((root/'Cargo.lock').read_bytes(),lock)
        self.assertEqual(entry.sha(Path(old['binary']['cargo_path'])),old['binary']['sha256'])

    def test_snapshot_identity_mismatch_is_rejected(self):
        root=self.fixture();receipt,record=self.build(root,'valid')
        Path(record['binary']['snapshot_path']).write_bytes(b'changed snapshot\n')
        with self.assertRaises(entry.EntryError) as raised:entry.validate_receipt(receipt,root)
        self.assertEqual(raised.exception.code,'E_ENTRY_IDENTITY')

    def test_build_script_source_change_prevents_launch(self):
        root=self.fixture()
        (root/'build.rs').write_text('fn main(){std::fs::write("compiler/main.rs", "fn main(){println!(\\\"changed\\\");}\\n").unwrap();}\n',encoding='utf-8')
        launch=Mock()
        with self.assertRaises(entry.EntryError) as raised:self.build(root,'changed-during-build',launch)
        launch.assert_not_called();self.assertEqual(raised.exception.code,'E_ENTRY_SOURCE_CHANGED')
        record=json.loads(raised.exception.receipt.read_text('utf-8'))
        self.assertEqual(record['build']['exit_code'],0)
        self.assertNotEqual(record['source_before']['inventory_sha256'],record['source_after']['inventory_sha256'])

    def test_duplicate_batch_refuses_overwrite(self):
        root=self.fixture();receipt,_=self.build(root,'valid')
        before={p.name:entry.sha(p) for p in receipt.parent.iterdir() if p.is_file()}
        with self.assertRaises(entry.EntryError) as raised:entry.prepare_build(root,'valid')
        self.assertEqual(raised.exception.code,'E_ENTRY_BATCH')
        self.assertEqual(before,{p.name:entry.sha(p) for p in receipt.parent.iterdir() if p.is_file()})

    def test_git_commit_and_dirty_source_are_recorded(self):
        root=self.fixture()
        for index,args in enumerate([['init','-q'],['add','Cargo.toml','Cargo.lock','rust-toolchain.toml','compiler'],['-c','user.name=CCL fixture','-c','user.email=fixture@example.invalid','commit','-q','-m','fixture baseline']]):
            process,record=entry.recorded_run(self.logs/self._testMethodName,'git-'+str(index),
                ['git','-C',str(root),*args],root,os.environ.copy(),15)
            self.assertIsNotNone(process,record)
            self.assertEqual(record['exit_code'],0,process.stderr.decode('utf-8',errors='replace'))
        clean=entry.source_identity(root);self.assertFalse(clean['git']['dirty'])
        self.edit(root,'dirty');dirty=entry.source_identity(root)
        self.assertEqual(clean['git']['commit'],dirty['git']['commit']);self.assertTrue(dirty['git']['dirty'])
        self.assertNotEqual(clean['inventory_sha256'],dirty['inventory_sha256'])
        entry.write_json(self.logs/self._testMethodName/'git-identities.json',dict(clean=clean,dirty=dirty))

    def test_git_empty_configuration_value_is_preserved(self):
        # A harmless synthetic empty Git value. Explicit env forwarding must
        # preserve it even if the Windows native environment lost the empty key.
        with patch.dict(os.environ,{'GIT_CONFIG_COUNT':'1','GIT_CONFIG_KEY_0':'ccl.entryProbe','GIT_CONFIG_VALUE_0':''}):
            identity=entry.git_identity(entry.ROOT,['Cargo.toml'])
            entry.write_json(self.logs/'empty-git-configuration.json',identity)
            self.assertTrue(identity['available'],identity)
            self.assertTrue(identity['commit'])


if __name__=='__main__':unittest.main()
