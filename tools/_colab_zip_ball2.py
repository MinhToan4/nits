import shutil,glob
print(len(glob.glob("/content/ball2/*")))
shutil.make_archive("/content/ball2_out","zip","/content/ball2")
print("zipped")
