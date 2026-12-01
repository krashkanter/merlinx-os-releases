# Builds server-20261123/: boot (server kernel + RTL8152) and system_ext (installed image + no-telephony XML).
# PC only, image files only. Inputs are the installed 20261117 images; nothing else changes.
from pathlib import Path
import hashlib, os, shlex, subprocess, shutil, sys
ws=Path(os.environ["WORKSPACE"])
p=ws/"artifacts/prebuilt-install"; old=p/"server-20261117"; work=p/"server-20261123"; work.mkdir(exist_ok=True)
src=Path.home()/"android/lineage"; avb=src/"external/avb/avbtool.py"; mkboot=src/"system/tools/mkbootimg"
fp="Redmi/lineage_merlinx/merlinx:17/CP2A.260605.016/00dc001c11:userdebug/release-keys"
def sha(f): return hashlib.sha256(Path(f).read_bytes()).hexdigest()
def run(*a): subprocess.run(list(map(str,a)),check=True)
what=sys.argv[1:] or ["boot","system_ext"]
if "boot" in what:
    kernel=Path.home()/"android/merlinx-build/artifacts/merlinx-server-usb-Image.gz"
    base=p/"official-boot-20261117.img"; assert sha(base).startswith("3e53d2414b87f018")
    cmds=shlex.split(subprocess.check_output(["python3",str(mkboot/"unpack_bootimg.py"),"--boot_img",str(base),"--out",str(work/"official"),"--format=mkbootimg"],text=True))
    cmds[cmds.index("--kernel")+1]=str(kernel)
    boot=work/"server-boot.img"
    run("python3",mkboot/"mkbootimg.py",*cmds,"--output",boot)
    run("python3",avb,"add_hash_footer","--image",boot,"--partition_name","boot","--partition_size","67108864","--algorithm","NONE","--prop","com.android.build.boot.os_version:17","--prop","com.android.build.boot.fingerprint:"+fp)
    (work/"boot.img").unlink(missing_ok=True); (work/"boot.img").symlink_to(boot.name)
    run("python3",avb,"verify_image","--image",boot)
    run("python3",mkboot/"unpack_bootimg.py","--boot_img",boot,"--out",work/"server")
    for n in ["dtb","ramdisk"]: assert (work/"official"/n).read_bytes()==(work/"server"/n).read_bytes(), n
    assert (work/"server/kernel").read_bytes()==kernel.read_bytes()
    print("boot", boot.stat().st_size, sha(boot), flush=True)
if "system_ext" in what:
    inst=old/"system_ext-services.img"; assert sha(inst)=="f47564f279731f1c56a379fa712d6220ac1246bb1624bb30bbcd4b1db3fd6177"
    image=work/"system_ext-services.img"; shutil.copyfile(inst,image)
    info=subprocess.check_output(["python3",str(avb),"info_image","--image",str(image)],text=True)
    run("python3",avb,"erase_footer","--image",image)
    ctx=work/"selinux-context"; ctx.write_bytes(b"u:object_r:system_file:s0\0")
    before=subprocess.check_output(["debugfs","-R","ls -l /etc/permissions",str(image)],text=True,stderr=subprocess.DEVNULL)
    src_xml=ws/"phone-init-extra/merlinx-no-telephony.xml"; tgt="/etc/permissions/merlinx-no-telephony.xml"
    for cmd in [f"write {src_xml} {tgt}",f"set_inode_field {tgt} mode 0100644",f"set_inode_field {tgt} uid 0",f"set_inode_field {tgt} gid 0",f"ea_set -f {ctx} {tgt} security.selinux"]:
        r=subprocess.run(["debugfs","-w","-R",cmd,str(image)],capture_output=True,check=True)
        errs=r.stderr.decode().splitlines()[1:]; assert not errs,(cmd,errs)
    assert subprocess.check_output(["debugfs","-R","cat "+tgt,str(image)])==src_xml.read_bytes()
    after=subprocess.check_output(["debugfs","-R","ls -l /etc/permissions",str(image)],text=True,stderr=subprocess.DEVNULL)
    added=[l for l in after.splitlines() if l not in before.splitlines()]
    print("permissions dir additions:", added, flush=True)
    run("e2fsck","-fn",image)
    run("python3",avb,"add_hashtree_footer","--image",image,"--partition_name","system_ext","--partition_size","582643712","--hash_algorithm","sha1","--algorithm","NONE","--do_not_generate_fec","--prop","com.android.build.system_ext.os_version:17","--prop","com.android.build.system_ext.fingerprint:"+fp,"--prop","com.android.build.system_ext.security_patch:2026-11-01")
    (work/"system_ext.img").unlink(missing_ok=True); (work/"system_ext.img").symlink_to(image.name)
    run("python3",avb,"verify_image","--image",image)
    print("system_ext", image.stat().st_size, sha(image), flush=True)
