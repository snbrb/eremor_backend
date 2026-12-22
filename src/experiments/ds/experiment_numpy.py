
import numpy as np

py_list = [1, 2, 3, 4, 5]

np_array = np.array([1, 2, 3, 4, 5])

print("Python list:", py_list, type(py_list))
print("NumPy array:", np_array, type(np_array))

#add ten to each element
py_list_plus_ten = [ i + 10 for i in py_list]
#add ten to each element in the numpy array
np_array_plus_ten = np_array + 10

print ("Python list plus ten:", py_list_plus_ten)
print ("NumPy array plus ten:", np_array_plus_ten)

matrix = np.array([[1, 2, 3], [4, 5, 6], [7, 8, 9]])
print("Matrix:\n", matrix)
print("Shape of the matrix:", matrix.shape)
#dimension vs rows and columns 
print("Number of dimensions:", matrix.ndim)
print("Size of the matrix:", matrix.size)
print("element at row 1, column 2:", matrix[0, 1])
print(matrix[0,:])