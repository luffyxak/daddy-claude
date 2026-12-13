import express from 'express'
import { notesRouter } from './routes/notes'

const app = express()
app.use('/notes', notesRouter)
app.listen(3000)
