import shutil,glob
print(len(glob.glob("/content/sens/*.npz")))
shutil.make_archive("/content/sens_out","zip","/content/sens")
print("zipped")
