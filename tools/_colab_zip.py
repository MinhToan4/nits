import shutil,glob
print(len(glob.glob("/content/out/*.npz")))
shutil.make_archive("/content/pose2_out","zip","/content/out")
print("zipped")
