import shutil,glob
print(len(glob.glob("/content/dets/*.npz")))
shutil.make_archive("/content/dets_out","zip","/content/dets")
print("zipped")
