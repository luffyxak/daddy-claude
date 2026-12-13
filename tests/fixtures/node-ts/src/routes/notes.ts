import { Router } from 'express'

export const notesRouter = Router()

notesRouter.get('/', (_req, res) => {
  res.json([])
})
